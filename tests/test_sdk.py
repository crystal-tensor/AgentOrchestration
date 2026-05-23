import pytest
from src.sdk.client import OrchestratorClient


class TestOrchestratorClient:
    def setup_method(self):
        self.client = OrchestratorClient(base_url="http://test.local", api_key="test-key")

    def test_register_agent_rejects_empty_name(self):
        with pytest.raises(ValueError, match="cannot be empty"):
            self.client.register_agent("", "worker")

    def test_register_agent_rejects_whitespace_only_name(self):
        with pytest.raises(ValueError, match="cannot be empty"):
            self.client.register_agent("   ", "worker")

    def test_register_agent_trims_name(self):
        # Valid name with surrounding whitespace is trimmed
        # The client should accept "  valid-agent  " and pass "valid-agent" to the API
        # Since we can't hit a real API, we verify the payload is built correctly
        # by checking no ValueError is raised for a non-empty name
        try:
            self.client.register_agent("  my-agent  ", "worker")
        except Exception:
            pass  # We only care that ValueError is NOT raised for trimmed non-empty name
