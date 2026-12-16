# Meilisearch

The `meilisearch` module provides [`MeilisearchContainer`](#testcontainers_community.meilisearch.MeilisearchContainer) for running [Meilisearch](https://www.meilisearch.com/) in Docker containers during integration tests.

## Installation

```bash
pip install testcontainers_community meilisearch
```

## Usage

```python
from meilisearch import Client
from testcontainers_community.meilisearch import MeilisearchContainer

with MeilisearchContainer() as meili:
    client = Client(meili.get_connection_url(), meili.get_master_key())

    index = client.index("movies")
    task = index.add_documents([{"id": 1, "title": "Movie"}])
    client.wait_for_task(task.task_uid)

    results = index.search("Movie")
    assert results["hits"][0]["id"] == 1
```

## Configuration

| Parameter | Default | Environment Variable | Description |
| --- | --- | --- | --- |
| `image` | `"getmeili/meilisearch:v1.53"` | — | Docker image to use. |
| `port` | `7700` | — | Exposed container HTTP port. |
| `meili_env` | `"production"` | `MEILI_ENV` | Meilisearch environment mode (`"production"` or `"development"`). |
| `master_key` | Random 32-byte URL-safe token | `MEILI_MASTER_KEY` | Master key used to authenticate API requests. |

!!! note
    When `meili_env="production"`, `master_key` must be at least 16 bytes long; otherwise `MeilisearchContainer` raises a `ValueError`.
    Telemetry is disabled automatically via `MEILI_NO_ANALYTICS=true`, and the container waits for `/health` to respond before returning.

## API Reference

::: testcontainers_community.meilisearch.MeilisearchContainer
