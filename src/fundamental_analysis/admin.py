from django.contrib import admin, messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.template.response import TemplateResponse

from common.services.constants import SYMBOL_SETTINGS

from .tasks import (
    classify_company_announcements_manually_task,
    classify_company_announcements_task,
)


admin.site.index_template = "admin/fundamental_analysis/index.html"


def symbol_settings_queue_view(request: HttpRequest) -> HttpResponse:
    settings_by_symbol = {
        setting.symbol.casefold(): setting for setting in SYMBOL_SETTINGS
    }

    if request.method == "POST":
        selected_settings = [
            settings_by_symbol[symbol.casefold()]
            for symbol in request.POST.getlist("symbols")
            if symbol.casefold() in settings_by_symbol
        ]
        action = request.POST.get("action")

        if not selected_settings:
            messages.error(request, "Select at least one symbol setting.")
        elif action not in {"automatic", "manual"}:
            messages.error(request, "Select a valid queue action.")
        else:
            task = (
                classify_company_announcements_task
                if action == "automatic"
                else classify_company_announcements_manually_task
            )
            for setting in selected_settings:
                task.delay(symbol=setting.symbol)
            symbols = ", ".join(setting.symbol for setting in selected_settings)
            messages.success(
                request,
                f"Queued {action} classification for: {symbols}",
            )
            return redirect("symbol-settings-queue")

    context = {
        **admin.site.each_context(request),
        "title": "Queue symbol classifications",
        "symbol_settings": SYMBOL_SETTINGS,
    }
    return TemplateResponse(
        request,
        "admin/fundamental_analysis/symbol_settings_queue.html",
        context,
    )
