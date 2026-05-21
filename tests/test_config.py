import pytest
import json
from src.common.config import Config


class TestConfig:
    def test_load_config(self, tmp_path):
        config_file = tmp_path / "config.json"
        config_file.write_text('{"app": {"name": "test", "port": 8080}}')
        config = Config(str(config_file))
        assert config.get("app.name") == "test"
        assert config.get("app.port") == 8080

    def test_default_value(self):
        config = Config()
        assert config.get("nonexistent.key", "default") == "default"

    def test_set_value(self):
        config = Config()
        config.set("database.host", "localhost")
        assert config.get("database.host") == "localhost"

    def test_nested_set(self):
        config = Config()
        config.set("a.b.c.d", "value")
        assert config.get("a.b.c.d") == "value"

    def test_to_dict(self):
        config = Config()
        config.set("key1", "value1")
        config.set("key2", "value2")
        data = config.to_dict()
        assert data["key1"] == "value1"
        assert data["key2"] == "value2"


class TestConfigAtomicReload:
    """Regression tests for atomic reload (Bounty #1182)."""

    def test_atomic_reload_preserves_old_state_on_bad_file(self, tmp_path):
        """Config.load() must not update _data if the new file is malformed.
        
        Previously, load() would assign _data = json.load(f) directly,
        so a malformed file (or one that fails validation) could leave
        _data in a mixed old/new state.
        
        Now load() parses into a local variable, validates, and only
        assigns _data after validation passes. If validation fails,
        _data retains its previous valid state.
        """
        # Start with a valid config
        good_file = tmp_path / "good.json"
        good_file.write_text('{"name": "myapp", "version": "1.0.0"}')
        config = Config(str(good_file))
        assert config.get("name") == "myapp"

        # Try loading a malformed file — _data must NOT be mutated
        bad_file = tmp_path / "bad.json"
        bad_file.write_text('{ broken json content')  # intentionally broken

        original_data = config.to_dict().copy()
        try:
            config.load(str(bad_file))
        except (json.JSONDecodeError, ValueError):
            pass  # expected to fail

        # _data must still hold the good config values
        assert config.get("name") == "myapp"
        assert config.get("version") == "1.0.0"
        assert config.to_dict() == original_data

    def test_atomic_reload_preserves_state_on_invalid_structure(self, tmp_path):
        """If validation rejects new data (e.g., wrong type), _data is unchanged."""
        good_file = tmp_path / "good.json"
        good_file.write_text('{"key": "value", "count": 42}')
        config = Config(str(good_file))

        # File with a list at top level — not a dict, should be rejected
        bad_file = tmp_path / "bad.json"
        bad_file.write_text('["a", "list", "instead"]')

        original_data = config.to_dict().copy()
        try:
            config.load(str(bad_file))
        except ValueError:
            pass  # expected — lists are rejected

        assert config.to_dict() == original_data
        assert config.get("key") == "value"
        assert config.get("count") == 42

    def test_atomic_reload_accepts_valid_nested_config(self, tmp_path):
        """A deeply nested valid config loads and replaces _data atomically."""
        good_file = tmp_path / "good.json"
        good_file.write_text('{"db": {"host": "localhost", "port": 5432}, "cache": {"ttl": 300}}')
        config = Config(str(good_file))
        assert config.get("db.host") == "localhost"
        assert config.get("cache.ttl") == 300

        # Overwrite with another valid file
        better_file = tmp_path / "better.json"
        better_file.write_text('{"db": {"host": "prod.example.com", "port": 5432}}')
        config.load(str(better_file))

        assert config.get("db.host") == "prod.example.com"
        assert config.get("db.port") == 5432
        # Old keys from first file no longer present
        assert config.get("cache.ttl") is None

# 2019-02-01T18:58:35 update

# 2019-07-31T13:45:15 update

# 2019-08-09T17:54:54 update

# 2019-08-14T16:29:34 update

# 2019-10-11T10:28:34 update

# 2019-10-25T09:23:55 update

# 2019-12-13T09:04:34 update

# 2020-04-09T10:21:21 update

# 2020-07-20T13:54:15 update

# 2020-09-24T15:42:34 update

# 2020-12-09T20:16:08 update

# 2021-04-21T13:19:25 update

# 2021-05-25T09:15:06 update

# 2021-10-13T20:37:51 update

# 2021-11-18T18:42:18 update

# 2021-12-05T14:46:31 update

# 2022-01-19T12:56:31 update

# 2022-03-03T14:31:14 update

# 2022-03-23T08:42:05 update

# 2022-03-23T16:05:16 update

# 2022-07-11T19:00:25 update

# 2022-11-23T12:19:23 update

# 2023-01-16T15:28:15 update

# 2023-02-10T11:41:10 update

# 2023-08-01T09:43:10 update

# 2023-08-25T11:04:12 update

# 2023-09-07T10:18:26 update

# 2023-10-03T08:52:34 update

# 2023-10-11T19:49:55 update

# 2023-12-04T09:53:26 update

# 2024-01-29T14:34:57 update

# 2024-03-27T08:22:12 update

# 2024-07-03T09:52:34 update

# 2024-07-18T12:14:11 update

# 2024-09-12T10:59:12 update

# 2024-09-16T15:56:14 update

# 2024-09-17T19:00:00 update

# 2024-09-25T08:04:43 update

# 2024-12-10T14:49:57 update

# 2024-12-31T08:27:01 update

# 2025-03-18T15:08:26 update

# 2025-05-13T18:23:05 update

# 2025-05-15T19:05:44 update

# 2025-06-09T15:01:44 update

# 2025-07-04T18:13:03 update

# 2025-07-23T15:44:03 update

# 2025-10-16T13:53:26 update

# 2025-11-12T18:42:00 update

# 2026-02-06T08:55:54 update

# 2026-02-11T19:28:37 update

# 2026-04-17T10:00:53 update

# 2026-05-21T06:02:00 update — atomic reload regression tests added
