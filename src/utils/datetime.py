from datetime import date, datetime, timedelta, timezone, tzinfo
from zoneinfo import ZoneInfo

# type: ignore[import-untyped]
import pandas_market_calendars as market_calendars

NYSE_TIMEZONE = ZoneInfo("America/New_York")
APPLICATION_TIMEZONE: tzinfo = timezone.utc
NYSE_CALENDAR = market_calendars.get_calendar("NYSE")


def datetime_now_with_timezone() -> datetime:
    return datetime.now(NYSE_TIMEZONE)


# def get_nyse_market_hours(
#     timestamp_date: date,
# ) -> Optional[tuple[datetime, datetime]]:
#     schedule = NYSE_CALENDAR.schedule(
#         start_date=timestamp_date,
#         end_date=timestamp_date,
#     )
#     if schedule.empty:
#         return None

#     market_open = schedule.iloc[0]["market_open"].to_pydatetime()
#     market_close = schedule.iloc[0]["market_close"].to_pydatetime()
#     return (
#         market_open.astimezone(NYSE_TIMEZONE),
#         market_close.astimezone(NYSE_TIMEZONE),
#     )


# def is_non_trading_day(timestamp_date: date) -> bool:
#     return get_nyse_market_hours(timestamp_date) is None


# def get_previous_nyse_trading_dates(
#     timestamp_date: date,
#     count: int,
# ) -> list[date]:
#     if count <= 0:
#         raise ValueError("count must be greater than zero")
#     lookback_days = max(count * 3, 30)
#     while True:
#         schedule = NYSE_CALENDAR.schedule(
#             start_date=timestamp_date - timedelta(days=lookback_days),
#             end_date=timestamp_date - timedelta(days=1),
#         )
#         dates = [timestamp.date() for timestamp in schedule.index]
#         if len(dates) >= count:
#             return dates[-count:]
#         lookback_days *= 2


# def utc__to__nyse_time(utc_timestamp: datetime) -> datetime:
#     return utc_timestamp.astimezone(NYSE_TIMEZONE)
