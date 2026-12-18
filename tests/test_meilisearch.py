import pytest
from meilisearch import Client
from meilisearch.errors import MeilisearchApiError

from testcontainers_community.meilisearch import MeilisearchContainer


@pytest.mark.integration
def test_docker_run_meilisearch():
    with MeilisearchContainer() as meili:
        client = Client(meili.get_connection_url(), meili.get_master_key())

        assert client.health()["status"] == "available"

        index = client.index("movies")
        task = index.add_documents([{"id": 1, "title": "Movie"}])
        client.wait_for_task(task.task_uid)

        assert index.search("Movie")["hits"][0]["id"] == 1


@pytest.mark.integration
def test_docker_run_meilisearch_requires_master_key():
    with MeilisearchContainer() as meili:
        client = Client(meili.get_connection_url())

        with pytest.raises(MeilisearchApiError):
            client.get_keys()


@pytest.mark.integration
def test_docker_run_meilisearch_custom_params():
    with MeilisearchContainer(
        port=8800,
        meili_env="development",
        master_key="dev-key",
    ) as meili:
        assert meili.get_master_key() == "dev-key"

        client = Client(meili.get_connection_url(), "dev-key")
        assert client.health()["status"] == "available"

        index = client.index("books")
        task = index.add_documents([{"id": 1, "title": "Dune"}])
        client.wait_for_task(task.task_uid)

        assert index.search("Dune")["hits"][0]["id"] == 1


def test_meilisearch_configuration_from_env_and_args(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("MEILI_ENV", "development")
    monkeypatch.setenv("MEILI_MASTER_KEY", "env-master-key")

    from_env = MeilisearchContainer()
    assert from_env.meili_env == "development"
    assert from_env.get_master_key() == "env-master-key"
    assert from_env.env["MEILI_HTTP_ADDR"] == "0.0.0.0:7700"

    from_args = MeilisearchContainer(
        port=8800,
        meili_env="production",
        master_key="explicit-master-key-16b",
    )
    assert from_args.port == 8800
    assert from_args.meili_env == "production"
    assert from_args.get_master_key() == "explicit-master-key-16b"
    assert from_args.env["MEILI_HTTP_ADDR"] == "0.0.0.0:8800"
    assert "8800" in from_args.ports


def test_meilisearch_rejects_short_master_key_in_production():
    with pytest.raises(ValueError, match="at least 16 bytes"):
        MeilisearchContainer(meili_env="production", master_key="short")


def test_meilisearch_allows_short_master_key_in_development():
    container = MeilisearchContainer(meili_env="development", master_key="short")
    assert container.get_master_key() == "short"
