# Swing Trading

## Docker development environment

Copy the environment templates and provide the required OpenAI and Slack
credentials:

```bash
cp env/db.example.env env/db.env
cp env/redis.example.env env/redis.env
cp env/openai.example.env env/openai.env
cp env/slack.example.env env/slack.env
cp env/classification.example.env env/classification.env
cp env/sec.example.env env/sec.env
```

Start Django, PostgreSQL, Redis, and the Celery worker:

```bash
docker compose up --build
```

Each environment file path can be overridden independently:

```bash
DB_ENV_FILE=env/db.production.env \
OPENAI_ENV_FILE=env/openai.production.env \
docker compose up --build
```

The Django application is available at <http://localhost:8000>. Database
migrations run automatically when the web container starts.

The local `src` directory is mounted into the application containers, so Django
development-server code changes are available without rebuilding the image.
Restart Celery or the Slack subscriber after changing code used by those
processes:

```bash
docker compose restart celery-worker slack-subscriber
```

The Slack Socket Mode subscriber starts with the other application services.
Its bot requires `files:write`, `files:read`, and `channels:history` scopes, and
the `message.channels` bot event subscription.

Run a management command in a one-off container, for example:

```bash
docker compose run --rm web \
  python src/manage.py dispatch_automatic_classifications_for_symbol \
  --symbol AAPL
```
