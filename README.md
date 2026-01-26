# Weather Dashboard

A Django application for tracking weather conditions with customizable widgets. Uses Open-Meteo API for weather data.

## Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) package manager
- Docker (optional)

## Getting Started

### Without Docker

1. Install dependencies:

```bash
uv sync
```

2. Run migrations:

```bash
uv run python src/manage.py migrate
```

3. Create a superuser (optional):

```bash
uv run python src/manage.py createsuperuser
```

4. Start the development server:

```bash
uv run python src/manage.py runserver
```

The app will be available at http://localhost:8000

### With Docker

1. Build and start the container:

```bash
docker compose up --build
```

This will automatically run migrations and start the server.

The app will be available at http://localhost:8000

To run in detached mode:

```bash
docker compose up -d --build
```

To stop:

```bash
docker compose down
```

## Usage

1. Visit http://localhost:8000
2. Create an account or sign in
3. View your weather dashboard (shows current location and your saved locations)

### Add a location

- Add by city name: Go to Dashboard → Add city (or `/dashboard/add/`).
- Add by coordinates: Go to Dashboard → Add city and use the map or latitude/longitude form (or `/dashboard/add-coords/`).

### Refresh a single card (HTMX)

Each card has a refresh button that fetches fresh weather from the API and updates only that card (no full page reload).

### Caching behavior

Weather for saved locations is cached in the database. The dashboard uses cached data if it is less than 15 minutes old; manual refresh always tries the API first and falls back to cache only if the API fails.

If the API fails and cached data exists, a warning is shown: “Could not refresh, showing last known data.”

### Auto-refresh (optional extra)

The dashboard includes a sequential auto-refresh: every 60 seconds, each card is refreshed one-by-one in grid order, with no overlapping cycles.

### Remove a location

Click the remove button on a card to delete it.

### Error handling

If weather data cannot be fetched and no cache exists, a friendly error state is shown on the card.

## Running tests

```bash
uv run python src/manage.py test
```

## Tradeoffs & Assumptions

- Caching is DB-backed for clarity and testability.
- No duplicate locations per user.
- API/network errors are handled.

## Project Structure

```
weather-dashboard/
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
├── uv.lock
└── src/
    ├── main/       # App
    ├── config/         # Django settings
    ├── templates/      # Jinja2 templates
    └── manage.py
```

The `accounts` folder was renamed because it now includes more than just authentication—it contains all main app logic (dashboard, weather, and auth). For this project size, keeping everything together is simpler than splitting into multiple folders.
