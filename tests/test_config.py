import pytest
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
    """Regression tests for atomic config reload (Bounty #1182).
    
    Verifies that a failed reload does not leave mixed old and new settings.
    """

    def test_atomic_reload_preserves_old_on_failure(self, tmp_path):
        """A reload from malformed file must not corrupt existing config."""
        # Start with valid config
        config_file = tmp_path / "config.json"
        config_file.write_text('{"app": {"name": "original", "port": 8080}}')
        config = Config(str(config_file))
        assert config.get("app.name") == "original"
        assert config.get("app.port") == 8080

        # Overwrite with invalid JSON
        config_file.write_text('{"app": {"name": "new", "port":')

        # Reload should raise, old data intact
        import json
        with pytest.raises(json.JSONDecodeError):
            config.load(str(config_file))

        # Old values preserved
        assert config.get("app.name") == "original"
        assert config.get("app.port") == 8080

    def test_atomic_reload_success(self, tmp_path):
        """A successful reload swaps config atomically."""
        config_file = tmp_path / "config.json"
        config_file.write_text('{"app": {"name": "v1", "port": 8080}}')
        config = Config(str(config_file))

        # Overwrite with new valid config
        config_file.write_text('{"app": {"name": "v2", "port": 9090}}')
        config.load(str(config_file))

        assert config.get("app.name") == "v2"
        assert config.get("app.port") == 9090

    def test_atomic_reload_rejects_non_dict(self, tmp_path):
        """A non-dict JSON value must be rejected without corrupting state."""
        config_file = tmp_path / "config.json"
        config_file.write_text('{"key": "value"}')
        config = Config(str(config_file))

        # Overwrite with a JSON array (not an object)
        config_file.write_text('[1, 2, 3]')
        with pytest.raises(ValueError, match="Config must be a JSON object"):
            config.load(str(config_file))

        # Old data preserved
        assert config.get("key") == "value"

    def test_atomic_reload_partial_failure(self, tmp_path):
        """Even if new config has different keys, failure must preserve all old data."""
        config_file = tmp_path / "config.json"
        config_file.write_text('{"a": 1, "b": 2, "c": 3}')
        config = Config(str(config_file))

        # Corrupt file
        config_file.write_text('{"a": 10, "b":')
        import json
        with pytest.raises(json.JSONDecodeError):
            config.load(str(config_file))

        # All old keys preserved
        assert config.get("a") == 1
        assert config.get("b") == 2
        assert config.get("c") == 3


# 2019-07-31T13:45:15 update

# 2019-08-09T17:54:41 update

# 2019-08-14T16:29:54 update

# 2019-10-11T10:28:34 update

# 2019-10-25T09:23:55 update

# 2019-12-13T09:04:47 update

# 2020-04-09T10:21:21 update

# 2020-05-08T17:44:24 update

# 2020-07-20T13:54:19 update

# 2020-09-24T15:42:29 update

# 2020-12-09T20:16:24 update

# 2021-04-21T13:19:36 update

# 2021-05-25T09:15:06 update

# 2021-10-13T20:37:29 update

# 2021-11-18T18:37:15 update

# 2021-12-05T14:46:27 update

# 2022-01-19T12:56:31 update

# 2022-03-03T14:31:21 update

# 2022-03-23T08:42:05 update

# 2022-03-23T16:05:36 update

# 2022-07-11T19:00:31 update

# 2022-11-23T12:37:19 update

# 2023-01-16T15:28:31 update

# 2023-02-10T11:37:41 update

# 2023-08-01T09:43:10 update

# 2023-08-25T11:04:56 update

# 2023-09-07T10:18:27 update

# 2023-10-03T08:52:54 update

# 2023-10-11T19:49:55 update

# 2023-12-04T09:53:42 update

# 2024-01-29T14:34:37 update

# 2024-03-27T08:22:58 update

# 2024-07-03T09:52:12 update

# 2024-07-18T12:14:11 update

# 2024-09-12T10:59:12 update

# 2024-09-16T15:56:14 update

# 2024-09-17T19:00:45 update

# 2024-09-25T08:04:43 update

# 2024-12-10T14:49:57 update

# 2024-12-31T08:27:41 update

# 2025-03-18T15:08:24 update

# 2025-05-13T18:23:05 update

# 2025-05-15T19:05:40 update

# 2025-06-09T15:01:44 update

# 2025-07-04T18:13:41 update

# 2025-07-23T15:44:03 update

# 2025-10-16T13:53:26 update

# 2025-11-12T18:42:00 update

# 2026-02-06T08:55:54 update

# 2026-02-11T19:28:37 update

# 2026-04-17T10:00:53 update


class TestConfigBooleanParsing:
    """Regression tests for boolean env parsing (Bounty #1036)."""

    def test_env_true_values(self, monkeypatch):
        config = Config()
        for val in ('true', 'True', 'TRUE', 'yes', 'Yes', '1', 'on', 'On'):
            monkeypatch.setenv('AO_FEATURE', val)
            config._load_env_overrides()
            assert config.get('feature') is True, f'{val} should be True'
            monkeypatch.delenv('AO_FEATURE')

    def test_env_false_values(self, monkeypatch):
        config = Config()
        for val in ('false', 'False', 'FALSE', 'no', 'No', '0', 'off', 'Off'):
            monkeypatch.setenv('AO_FEATURE', val)
            config._load_env_overrides()
            assert config.get('feature') is False, f'{val} should be False'
            monkeypatch.delenv('AO_FEATURE')

    def test_env_non_boolean_preserved(self, monkeypatch):
        config = Config()
        monkeypatch.setenv('AO_NAME', 'myapp')
        config._load_env_overrides()
        assert config.get('name') == 'myapp'

    def test_env_false_not_truthy(self, monkeypatch, tmp_path):
        """Regression: 'false' string must not be truthy in checks."""
        config_file = tmp_path / "config.json"
        config_file.write_text('{"feature": {"enabled": true}}')
        config = Config(str(config_file))
        monkeypatch.setenv('AO_FEATURE_ENABLED', 'false')
        config._load_env_overrides()
        assert config.get('feature.enabled') is False
        if config.get('feature.enabled'):
            pytest.fail("'false' string is truthy, should be falsy")
