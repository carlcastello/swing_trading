from decimal import Decimal
from typing import Optional

from clients.slack.client import SlackClient
from clients.slack.datatypes import Notification
from ticker_analysis.services.datatypes.analysis_results import AnalysisResults


class CommunicationService:
    def __init__(self, slack_client: Optional[SlackClient] = None) -> None:
        self._slack_client = slack_client or SlackClient()

    def notify_on_analysis_results(self, analysis_results: AnalysisResults) -> None:
        message = self.format_analysis_results(analysis_results)
        self._slack_client.send_notification(Notification(text=message))

    @staticmethod
    def format_analysis_results(analysis_results: AnalysisResults) -> str:
        indicator = analysis_results.indicator
        average_true_range = indicator.true_range
        symbol = analysis_results.symbol
        direction = analysis_results.direction.value.title()
        sma_50 = CommunicationService._format_decimal(indicator.sma_50.value)
        sma_200 = CommunicationService._format_decimal(indicator.sma_200.value)
        atr = CommunicationService._format_decimal(
            average_true_range.average_true_range
        )
        true_range = CommunicationService._format_decimal(
            average_true_range.true_range
        )

        return "\n".join((
            f"*{symbol} — {direction} Breakout*",
            "",
            f"*Direction:* {direction}",
            "*Indicators:*",
            f"• SMA {indicator.sma_50.n}: `{sma_50}`",
            f"• SMA {indicator.sma_200.n}: `{sma_200}`",
            f"• ATR {average_true_range.period}: `{atr}`",
            f"• Current true range: `{true_range}`",
        ))

    @staticmethod
    def _format_decimal(value: Decimal) -> str:
        return f"{value:,.2f}"
