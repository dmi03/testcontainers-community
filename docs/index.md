---
title: Home
---

# testcontainers-community

Community-maintained additional container modules for [testcontainers-python](https://github.com/testcontainers/testcontainers-python).

## Requirements

- Python 3.10+
- Docker (or a Docker-compatible runtime)
- `testcontainers>=4.15.0`

## Installation

Install the core package:

=== "uv"

    ```bash
    uv add --dev testcontainers_community
    ```

=== "pip"

    ```bash
    pip install testcontainers_community
    ```

To install optional dependencies for a specific module (following the `testcontainers-python` convention):

=== "uv"

    ```bash
    uv add --dev "testcontainers_community[<module>]"
    ```

=== "pip"

    ```bash
    pip install "testcontainers_community[<module>]"
    ```

## Available Modules

| Module | Container Class | Default Image | Documentation |
| --- | --- | --- | --- |
| Meilisearch | `MeilisearchContainer` | `getmeili/meilisearch:v1.53` | [Meilisearch](modules/meilisearch.md) |

