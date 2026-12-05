from app.core.i18n import N_
from typing import List, Dict, Any, Optional
from fastapi import APIRouter
from sqlalchemy.orm import Session
from app.core.plugins import BasePlugin
from app.plugins.random_quotes.config import DEFAULT_REFRESH_SECONDS, REFRESH_KEY
from app.plugins.random_quotes.models import QuoteORM
from app.plugins.random_quotes.router import router as quotes_api_router, seed_initial_quotes_if_empty


class RandomQuotesPlugin(BasePlugin):
    """Example plugin introducing random quotes dashboard widget, API endpoints, permissions, and database models."""

    id = "random_quotes"
    name = "Random Quotes"
    version = "1.1.0"
    description = "Integrates a dynamic widget with random motivational and technical quotes into the Dashboard."
    author = "ZenShop Core Team"

    def get_permissions(self) -> List[Dict[str, str]]:
        return [
            {"code": "quotes:read", "description": N_("View random quotes widget on dashboard")},
            {"code": "quotes:manage", "description": N_("Manage and add new quotes to system")},
        ]

    def get_models(self) -> List[Any]:
        return [QuoteORM]

    def get_api_router(self) -> Optional[APIRouter]:
        return quotes_api_router

    def get_dashboard_widgets(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": "random_quotes_widget",
                "title": N_("Quote of the Day"),
                "template": "random_quotes/templates/dashboard_widget.jinja2",
                "permission": "quotes:read",
            }
        ]

    def get_extra_settings_schema(self) -> List[Dict[str, Any]]:
        return [
            {
                "key": REFRESH_KEY,
                "label": N_("Quotes Auto-Refresh Interval (Seconds)"),
                "type": "number",
                "default": DEFAULT_REFRESH_SECONDS,
                "description": N_("Interval in seconds to rotate the quotes of the dashboard widget (minimum 5, 0 turns it off)."),
            }
        ]

    def get_custom_layout_widgets(self) -> List[Dict[str, Any]]:
        return [
            {
                "type": "plugin_widget",
                "plugin_id": "random_quotes",
                "widget_id": "random_quotes_widget",
                "title": N_("Random Quotes Widget"),
                "description": N_("Displays inspirational e-commerce & tech quote of the day"),
                "icon": "ti ti-quote",
                "grapesjs_block": {
                    "id": "zenshop-plugin-quotes",
                    "label": N_("Random Quotes"),
                    "category": "ZenShop Widgets",
                    "content": """
                        <div class="bg-slate-900/90 border border-white/10 p-8 space-y-4 my-8 zenshop-dynamic-widget" data-widget="plugin-widget" data-zenshop-widget="plugin-widget" data-plugin="random_quotes">
                            <div class="text-white font-bold flex items-center gap-2 mb-4 justify-center">
                                <i class="ti ti-puzzle text-xl text-slate-400"></i>
                                Random Quote of the Day
                            </div>
                            <div class="p-6 bg-slate-950/60 border border-white/5 text-slate-300 text-center text-sm italic zenshop-quote-content">
                                "The only true wisdom is in knowing you know nothing." - Socrates
                            </div>
                        </div>
                    """,
                    "attributes": {"class": "gjs-block-custom"},
                },
            }
        ]

    def on_enable(self, session: Session) -> None:
        """Seed initial quotes when plugin is enabled."""
        seed_initial_quotes_if_empty(session)

    def on_settings_update(self, settings_data: Dict[str, Any], session: Session) -> None:
        """Hook triggered when public store configuration settings are updated."""
        pass

