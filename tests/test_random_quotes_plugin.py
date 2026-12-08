"""Random Quotes plugin: registration, permissions, quotes API and its self-contained dashboard widget.

Run from a ZenShop checkout (it needs ZenShop's conftest and database fixtures):
install the plugin as app/plugins/random_quotes, copy this file into ZenShop/tests/ and run pytest.
"""

import inspect

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.plugins import plugin_manager
from app.main import app
from app.plugins.random_quotes.config import REFRESH_KEY, refresh_seconds
from tests.conftest import ADMIN_HEADERS

client = TestClient(app)


def test_plugin_discovery_and_registration():
    """Verify plugin_manager discovers and registers random_quotes plugin."""
    plugin = plugin_manager.get_plugin("random_quotes")
    assert plugin is not None
    assert plugin.name == "Random Quotes"
    assert plugin.version == "1.1.0"
    
    perms = [p["code"] for p in plugin.get_permissions()]
    assert "quotes:read" in perms
    assert "quotes:manage" in perms


def test_random_quotes_api_endpoints():
    """Verify GET /api/v1/plugins/random-quotes/quote and /quotes endpoints."""
    # Get single quote
    res_single = client.get(f"{settings.API_V1_STR}/plugins/random-quotes/quote", headers=ADMIN_HEADERS)
    assert res_single.status_code == 200
    quote_data = res_single.json()
    assert "quote" in quote_data
    assert "author" in quote_data
    assert "category" in quote_data

    # Get all quotes
    res_all = client.get(f"{settings.API_V1_STR}/plugins/random-quotes/quotes", headers=ADMIN_HEADERS)
    assert res_all.status_code == 200
    quotes_list = res_all.json()
    assert isinstance(quotes_list, list)
    assert len(quotes_list) >= 8

    # Create new quote as admin
    new_quote_payload = {
        "quote": "The secret to getting ahead is getting started.",
        "author": "Mark Twain",
        "category": "motivation"
    }
    res_create = client.post(
        f"{settings.API_V1_STR}/plugins/random-quotes/quotes",
        json=new_quote_payload,
        headers=ADMIN_HEADERS,
    )
    assert res_create.status_code == 200
    created_quote = res_create.json()
    assert created_quote["quote"] == new_quote_payload["quote"]
    assert created_quote["author"] == new_quote_payload["author"]


def test_self_contained_plugin_widget_and_grapesjs_block():
    """Verify that plugin dashboard widget lives inside plugin folder and registers its GrapesJS block."""
    from pathlib import Path

    plugin = plugin_manager.get_plugin("random_quotes")
    assert plugin is not None

    # 1. Dashboard widget template path
    widgets = plugin.get_dashboard_widgets()
    assert len(widgets) > 0
    widget_template = widgets[0]["template"]
    assert widget_template == "random_quotes/templates/dashboard_widget.jinja2"

    # 2. Template file exists inside app/plugins/random_quotes/templates/
    plugin_dir = Path(inspect.getfile(type(plugin))).resolve().parent.parent
    template_file = plugin_dir / widget_template
    assert template_file.exists()

    # 3. Self-registered GrapesJS block
    layout_widgets = plugin.get_custom_layout_widgets()
    assert len(layout_widgets) > 0
    grapes_block = layout_widgets[0].get("grapesjs_block")
    assert grapes_block is not None
    assert grapes_block["id"] == "zenshop-plugin-quotes"
    assert "zenshop-dynamic-widget" in grapes_block["content"]


@pytest.mark.parametrize("stored,expected", [
    (None, 30), ("", 30), ("abc", 30), ("inf", 30), (0, 0), (-5, 0), (1, 5), ("45", 45), (10**9, 86400),
])
def test_refresh_seconds(stored, expected):
    assert refresh_seconds({REFRESH_KEY: stored}) == expected


def test_widget_config_endpoint():
    """The widget reads its rotation interval from the plugin settings."""
    url = f"{settings.API_V1_STR}/plugins/random-quotes/config"
    res = client.get(url, headers=ADMIN_HEADERS)
    assert res.status_code == 200
    assert res.json()["auto_refresh_seconds"] >= 0
    assert TestClient(app).get(url).status_code in (401, 403)
