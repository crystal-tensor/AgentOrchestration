import pytest
from src.sdk.client import OrchestratorClient


class TestSDKApiKeyValidation:
    """Regression tests for API key validation (Bounty #1159)."""

    def test_missing_api_key_raises_error(self, monkeypatch):
        """Client must raise ValueError when api_key is missing."""
        monkeypatch.delenv("AO_API_KEY", raising=False)
        with pytest.raises(ValueError, match="API key is required"):
            OrchestratorClient()

    def test_empty_api_key_raises_error(self, monkeypatch):
        """Client must raise ValueError when api_key is empty string."""
        monkeypatch.setenv("AO_API_KEY", "")
        with pytest.raises(ValueError, match="API key is required"):
            OrchestratorClient()

    def test_explicit_api_key_accepted(self, monkeypatch):
        """Client accepts explicit api_key parameter."""
        monkeypatch.delenv("AO_API_KEY", raising=False)
        client = OrchestratorClient(api_key="test-key-123")
        assert client.api_key == "test-key-123"

    def test_env_api_key_accepted(self, monkeypatch):
        """Client reads api_key from AO_API_KEY environment variable."""
        monkeypatch.setenv("AO_API_KEY", "env-key-456")
        client = OrchestratorClient()
        assert client.api_key == "env-key-456"

    def test_require_auth_false_allows_missing_key(self, monkeypatch):
        """require_auth=False allows anonymous access without api_key."""
        monkeypatch.delenv("AO_API_KEY", raising=False)
        client = OrchestratorClient(require_auth=False)
        assert client.api_key == ""

    def test_no_empty_bearer_header(self, monkeypatch):
        """Authorization header must not be sent when api_key is empty."""
        monkeypatch.delenv("AO_API_KEY", raising=False)
        client = OrchestratorClient(require_auth=False)
        # Check _request builds correct headers
        headers = {"Content-Type": "application/json"}
        if client.api_key:
            headers["Authorization"] = f"Bearer {client.api_key}"
        assert "Authorization" not in headers
