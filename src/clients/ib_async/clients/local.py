import json
from datetime import date, datetime
from pathlib import Path
from typing import Any

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from ..datatypes.historical_bars import (GetHistoricalBarsRequest,
                                         GetHistoricalBarsResponse,
                                         HistoricalBar)
from .base import HistoricalDataClient


class LocalHistoricalDataClient(HistoricalDataClient):
    def __init__(self) -> None:
        configured_root = settings.HISTORICAL_BARS_DOCUMENT_ROOT
        if not configured_root:
            raise ImproperlyConfigured(
                "HISTORICAL_BARS_DOCUMENT_ROOT must be configured when "
                "using LocalHistoricalDataClient."
            )
        self._document_root = Path(configured_root)

    def get_historical_bars(
        self,
        request: GetHistoricalBarsRequest,
    ) -> GetHistoricalBarsResponse:
        requested_date = request.end_datetime.date()
        document_path = self._document_path(request, requested_date)

        try:
            with document_path.open(encoding="utf-8") as document:
                payload = json.load(document)
        except FileNotFoundError as error:
            raise FileNotFoundError(
                f"Historical bars document not found: {document_path}"
            ) from error
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Historical bars document is not valid JSON: {document_path}"
            ) from error

        self._validate_metadata(
            payload, request, requested_date, document_path)
        bars = self._parse_bars(payload, requested_date, document_path)
        return GetHistoricalBarsResponse(contract=request.contract, bars=bars)

    def _document_path(
        self,
        request: GetHistoricalBarsRequest,
        requested_date: date,
    ) -> Path:
        symbol = self._safe_path_component(request.contract.symbol, "symbol")
        bar_size = self._safe_path_component(
            request.bar_size.replace(" ", "-"),
            "bar size",
        )
        return self._document_root / symbol / bar_size / f"{requested_date}.json"

    @staticmethod
    def _safe_path_component(value: str, field_name: str) -> str:
        if not value or value in {".", ".."} or "/" in value or "\\" in value:
            raise ValueError(f"Invalid {field_name} path component: {value!r}")
        return value

    @staticmethod
    def _validate_metadata(
        payload: Any,
        request: GetHistoricalBarsRequest,
        requested_date: date,
        document_path: Path,
    ) -> None:
        if not isinstance(payload, dict):
            raise ValueError(f"Expected a JSON object in {document_path}")

        expected = {
            "symbol": request.contract.symbol,
            "exchange": request.contract.exchange,
            "currency": request.contract.currency,
            "date": requested_date.isoformat(),
            "duration": request.duration,
            "bar_size": request.bar_size,
            "what_to_show": request.what_to_show,
            "use_rth": request.use_rth,
        }
        for field_name, expected_value in expected.items():
            if payload.get(field_name) != expected_value:
                raise ValueError(
                    f"Historical bars document {document_path} has invalid "
                    f"{field_name!r}: expected {expected_value!r}, "
                    f"received {payload.get(field_name)!r}."
                )

    @staticmethod
    def _parse_bars(
        payload: dict[str, Any],
        requested_date: date,
        document_path: Path,
    ) -> list[HistoricalBar]:
        raw_bars = payload.get("bars")
        if not isinstance(raw_bars, list):
            raise ValueError(f"Expected a 'bars' array in {document_path}")

        bars: list[HistoricalBar] = []
        for index, raw_bar in enumerate(raw_bars):
            try:
                timestamp = datetime.fromisoformat(raw_bar["timestamp"])
                bar = HistoricalBar(
                    timestamp=timestamp,
                    open=float(raw_bar["open"]),
                    high=float(raw_bar["high"]),
                    low=float(raw_bar["low"]),
                    close=float(raw_bar["close"]),
                    volume=float(raw_bar["volume"]),
                )
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError(
                    f"Invalid bar at index {index} in {document_path}"
                ) from error

            if timestamp.tzinfo is None:
                raise ValueError(
                    f"Bar at index {index} in {document_path} must include "
                    "a timezone offset."
                )
            if timestamp.date() != requested_date:
                raise ValueError(
                    f"Bar at index {index} in {document_path} is outside "
                    f"the requested date {requested_date}."
                )
            bars.append(bar)

        if any(
            current.timestamp >= following.timestamp
            for current, following in zip(bars, bars[1:])
        ):
            raise ValueError(
                f"Bars in {document_path} must have unique timestamps in "
                "ascending order."
            )
        return bars
