from typing import List, Dict, Any, Optional
from fastapi import APIRouter
from sqlalchemy.orm import Session
from app.core.plugins import BasePlugin
from app.plugins.random_quotes.models import QuoteORM
from app.plugins.random_quotes.router import router as quotes_api_router, seed_initial_quotes_if_empty


class RandomQuotesPlugin(BasePlugin):
    """Example plugin introducing random quotes dashboard widget, API endpoints, permissions, and database models."""

    id = "random_quotes"
    name = "Random Quotes"
    version = "1.0.0"
    description = "Integrates a dynamic widget with random motivational and technical quotes into the Dashboard."
    author = "ZenShop Core Team"

    def get_permissions(self) -> List[Dict[str, str]]:
        return [
            {"code": "quotes:read", "description": "View random quotes widget on dashboard"},
            {"code": "quotes:manage", "description": "Manage and add new quotes to system"},
        ]

    def get_models(self) -> List[Any]:
        return [QuoteORM]

    def get_api_router(self) -> Optional[APIRouter]:
        return quotes_api_router

    def get_dashboard_widgets(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": "random_quotes_widget",
                "title": "Quote of the Day",
                "template": "plugins/random_quotes/dashboard_widget.jinja2",
                "permission": "quotes:read",
            }
        ]

    def on_enable(self, session: Session) -> None:
        """Seed initial quotes when plugin is enabled."""
        seed_initial_quotes_if_empty(session)
