## Summary

<!-- Describe the changes in this pull request and why they are needed. -->

## Related Issue

<!-- Link an issue with Closes/Fixes/Resolves (#123 or full URL) to auto-close it when this PR is merged. Remove if not applicable. -->

Closes #

## Type of Change

- [ ] New container module (`feat(<module>)`)
- [ ] Bug fix (`fix`)
- [ ] Documentation (`docs`)
- [ ] Tests, CI, refactoring, or maintenance (`test`, `ci`, `refactor`, `chore`)

## Checklist

### General

- [ ] PR title and commit messages follow [Conventional Commits](https://github.com/dmi03/testcontainers-community/blob/main/CONTRIBUTING.md#commit-message-style)
- [ ] `uv run ruff check --no-fix .` and `uv run ruff format --check .` pass
- [ ] `uv run mypy testcontainers_community tests scripts` passes
- [ ] `uv run python scripts/check_modules.py` passes
- [ ] `uv run mkdocs build --strict` passes
- [ ] `uv run pytest` passes

### New Container Module (check if applicable)

- [ ] Container lives under `testcontainers_community/<module>/` and is exported from `__init__.py` (not re-exported in root `__init__.py`)
- [ ] Module entry is added to `[project.optional-dependencies]` in `pyproject.toml` in alphabetical order (even as `[]` if it has no extra runtime dependencies)
- [ ] Test-only client libraries are added to `[dependency-groups].test` in alphabetical order (without duplicating extras) and `uv.lock` is updated
- [ ] Tests are added in `tests/test_<module>.py` with `@pytest.mark.integration` on Docker tests
- [ ] Documentation is added in `docs/modules/<module>.md` and the module is added to `## Available Modules` in `docs/index.md` in alphabetical order
