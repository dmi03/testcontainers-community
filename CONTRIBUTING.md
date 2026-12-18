# Contributing to testcontainers-community

Thank you for contributing to `testcontainers-community`! This guide explains how to add new container integrations, organize dependencies and documentation, run checks locally, and format commit messages.

## Development Setup

Requirements:

- Python 3.10+
- [uv](https://docs.astral.sh/uv/)
- Docker (or a Docker-compatible runtime)

Install all dependency groups and extras:

```bash
uv sync --all-groups --all-extras
```

## Adding a New Integration

Every container integration follows the same structure as `testcontainers-python`.

### 1. Create the Module Package

Create a subpackage under `testcontainers_community/<module>/`:

```text
testcontainers_community/
└── <module>/
    └── __init__.py
```

- **`__init__.py` is required** and must expose the container class (named with the `Container` suffix, e.g. `MyServiceContainer`) so users can import it directly:
  ```python
  from testcontainers_community.<module> import MyServiceContainer
  ```
- Do **not** re-export container classes in the root `testcontainers_community/__init__.py`.
- Inherit from `DockerContainer` (or an appropriate base class from `testcontainers`) and configure a proper wait strategy (e.g., `HttpWaitStrategy`, `LogMessageWaitStrategy`).
- Add full type annotations (`mypy` runs in `strict = true` mode).
- Write Google-style docstrings with standard Markdown fenced code blocks (` ```python `) rather than Sphinx/RST directives so `mkdocstrings` renders the API Reference cleanly.

### 2. Register Dependencies in `pyproject.toml`

Every module **must** have an entry under `[project.optional-dependencies]` in `pyproject.toml`, even if it has no extra dependencies (use an empty list as a placeholder):

```toml
[project.optional-dependencies]
meilisearch = []
my_module = ["some-sdk>=1.0"]
```

**Important dependency rule:**

- Add a library to `[project.optional-dependencies]` **only if the container class itself directly interacts with it** during initialization or runtime (for example, to initialize state or connect inside the container class). Do **not** add a client library simply because the container runs that service (e.g., do not add a PostgreSQL driver just because the container runs Postgres).
- If a client library is needed **only for testing** the container, add it under `[dependency-groups].test` instead.
- Never duplicate a dependency that is already listed in `[project.optional-dependencies]` inside `[dependency-groups].test`.

**Alphabetical order:**

- Keep all module entries in `[project.optional-dependencies]` sorted **alphabetically**.
- Keep libraries inside `[dependency-groups].test` sorted **alphabetically**.

After editing `pyproject.toml`, update `uv.lock` and commit both files together:

```bash
uv sync --all-groups --all-extras
```

### 3. Write Tests

Create `tests/test_<module>.py`:

- Mark tests that spin up Docker containers with `@pytest.mark.integration`.
- Include integration tests that verify the container starts cleanly, passes its wait strategy, and works with a real client (including custom configuration options where relevant).
- Add fast unit tests for any custom validation, environment variable handling, or argument parsing logic.

### 4. Add Documentation

1. Create `docs/modules/<module>.md` covering:
   - Short overview and installation instructions
   - Usage example
   - Configuration table (parameters, defaults, environment variables)
   - Auto-generated API Reference using `mkdocstrings`:
     ```markdown
     ## API Reference

     ::: testcontainers_community.<module>.<Name>Container
     ```
   MkDocs discovers files under `docs/modules/` automatically — you do not need to edit `mkdocs.yml`.

2. Add your module to the **`## Available Modules`** table in `docs/index.md`.
   - **Alphabetical order:** Keep rows in `## Available Modules` in `docs/index.md` sorted **alphabetically** by module name.

## Running Checks Locally

CI validates code style, static types, module structure, documentation builds, and tests across Python 3.10–3.15. Run these checks before opening a PR:

```bash
# Linting & formatting
uv run ruff check --no-fix .
uv run ruff format --check .

# Static type checking
uv run mypy testcontainers_community tests scripts

# Module structure check (verifies extras, docs, and test file exist for every *Container module)
uv run python scripts/check_modules.py

# Documentation build
uv run mkdocs build --strict

# Test suite (requires Docker for integration tests)
uv run pytest
```

To run only fast unit tests without Docker:

```bash
uv run pytest -m "not integration"
```

## Commit Message Style

This project follows [Conventional Commits](https://www.conventionalcommits.org/), matching `testcontainers-python`:

```text
<type>(<scope>): <short imperative description>
```

- Write commit messages in **English**.
- Use the imperative mood in lowercase and omit a trailing period (e.g., `add`, `fix`, `update` — not `added` or `fixes`).
- Keep the subject line concise (ideally under 72 characters).

### Commit Types

| Type | When to use |
| --- | --- |
| `feat` | Adding a new container module or new public feature |
| `fix` | Fixing a bug in a container module, config, or script |
| `docs` | Documentation changes (`docs/`, `README.md`, `CONTRIBUTING.md`) |
| `test` | Adding or updating tests without changing library behavior |
| `refactor` | Code restructuring that does not change public behavior |
| `ci` | GitHub Actions workflows and CI scripts (`scripts/`, `.github/`) |
| `build` | Build system or packaging changes (`hatchling`, metadata) |
| `chore` | Maintenance tasks (updating `uv.lock`, classifiers, configs) |

### Scopes

The scope is optional and identifies the area affected by the change:

| Scope | Meaning |
| --- | --- |
| `<module>` | A specific container module (e.g., `meilisearch`, `clickhouse`) |
| `deps` | Dependencies, `uv.lock`, or `pyproject.toml` configuration |
| `docs` | Documentation site, MkDocs config, or pages |
| `ci` | CI/CD workflows or validation scripts |

Omit the scope when a change spans multiple areas or applies to the repository as a whole.

### Examples

```text
feat(meilisearch): add MeilisearchContainer module
fix(meilisearch): configure MEILI_HTTP_ADDR env var
test(meilisearch): add integration and unit tests for custom configuration
docs: add contributing guide
chore(deps): update uv.lock
ci: add script to validate container module structure, extras, docs, and tests
refactor: remove container re-exports from root __init__.py
```
