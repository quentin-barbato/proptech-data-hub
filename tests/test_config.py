import pytest

from proptech_data_hub.config import postgres_config

SETTINGS = {
    "POSTGRES_HOST": "db.example",
    "POSTGRES_PORT": "5433",
    "POSTGRES_DB": "demo",
    "POSTGRES_USER": "tester",
    "POSTGRES_PASSWORD": "fake-secret",
}


@pytest.fixture
def env_file(tmp_path, monkeypatch):
    for key in SETTINGS:
        monkeypatch.delenv(key, raising=False)
    path = tmp_path / ".env"
    path.write_text("".join(f"{key}={value}\n" for key, value in SETTINGS.items()))
    return path


def test_postgres_config_reads_file_and_environment(env_file, monkeypatch):
    assert postgres_config(env_file) == {
        "host": "db.example",
        "port": 5433,
        "dbname": "demo",
        "user": "tester",
        "password": "fake-secret",
    }
    monkeypatch.setenv("POSTGRES_HOST", "localhost")
    monkeypatch.setenv("POSTGRES_PORT", "65535")
    config = postgres_config(env_file)
    assert config["host"] == "localhost"
    assert config["port"] == 65535


@pytest.mark.parametrize("key", SETTINGS)
def test_empty_override_is_rejected(env_file, monkeypatch, key):
    monkeypatch.setenv(key, "")
    with pytest.raises(ValueError, match=key) as error:
        postgres_config(env_file)
    assert "fake-secret" not in str(error.value)


@pytest.mark.parametrize("port", ["0", "65536", "invalid-port"])
def test_invalid_port_is_rejected(env_file, monkeypatch, port):
    monkeypatch.setenv("POSTGRES_PORT", port)
    with pytest.raises(ValueError, match="POSTGRES_PORT") as error:
        postgres_config(env_file)
    assert "fake-secret" not in str(error.value)
    assert "invalid-port" not in str(error.value)
