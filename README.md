# ZenShop Random Quotes plugin

An example plugin for [ZenShop](https://github.com/DigitalMori/ZenShop): a quote widget on the dashboard. It shows how a plugin adds database models, API endpoints, permissions, settings and widgets.

## Features

- Dashboard widget **Quote of the Day** and a layout editor block.
- Sample quotes are added when the plugin is enabled and the table is empty.
- Setting **Quotes Auto-Refresh Interval (Seconds)**, default 30. The widget shows a new quote at this interval (minimum 5, 0 turns it off); background tabs are skipped.

## API

Under `/api/v1/plugins/random-quotes`:

| Endpoint | Permission | Purpose |
|---|---|---|
| `GET /config` | `quotes:read` | Rotation interval of the widget. |
| `GET /quote` | `quotes:read` | One random quote. |
| `GET /quotes` | `quotes:read` | All quotes. |
| `POST /quotes` | `quotes:manage` | Add a quote: `quote`, `author`, `category` (default `zen`). |

## Structure

| File | Role |
|---|---|
| `config.py` | Reading of the plugin settings |
| `plugin.py` | Metadata and the hooks used by the core |
| `models.py` | Table `plugin_random_quotes` |
| `service.py` | Repository and use cases |
| `router.py` | HTTP adapter |
| `templates/dashboard_widget.jinja2` | Dashboard widget |
| `locales/it.json` | Italian translations |

## Install

Copy this repository to `app/plugins/random_quotes` of a ZenShop checkout, then enable the plugin from the **Plugins** page and fill in its settings.

## Tests

The tests in `tests/` use ZenShop's fixtures: copy this repository to `app/plugins/random_quotes` of a ZenShop checkout (a copy, not a symlink: the core refuses plugin folders outside `app/plugins`), then run from the ZenShop folder:

```bash
ENVIRONMENT=development python -m pytest -p tests.conftest <path to this repository>/tests
```

## License

GNU Affero General Public License v3.0 (see [LICENSE](LICENSE)), the same as ZenShop.
