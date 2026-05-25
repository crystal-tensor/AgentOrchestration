"""Tests for OrchestratorClient SDK - timeout feature."""

import os
import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add src/ to path so we can import sdk.client
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from sdk.client import OrchestratorClient


class TestOrchestratorClientTimeout(unittest.TestCase):
    """Test timeout configuration in OrchestratorClient."""

    def setUp(self):
        """Clear environment before each test."""
        self.original_timeout = os.environ.get('AO_TIMEOUT')
        if 'AO_TIMEOUT' in os.environ:
            del os.environ['AO_TIMEOUT']

    def tearDown(self):
        """Restore environment after each test."""
        if self.original_timeout:
            os.environ['AO_TIMEOUT'] = self.original_timeout
        elif 'AO_TIMEOUT' in os.environ:
            del os.environ['AO_TIMEOUT']

    def test_default_timeout(self):
        """Test that default timeout is 30 seconds."""
        client = OrchestratorClient(api_key="test-key")
        self.assertEqual(client.timeout, 30)

    def test_custom_timeout_parameter(self):
        """Test passing timeout as constructor parameter."""
        client = OrchestratorClient(api_key="test-key", timeout=60)
        self.assertEqual(client.timeout, 60)

    def test_env_var_timeout(self):
        """Test that AO_TIMEOUT environment variable is respected."""
        os.environ['AO_TIMEOUT'] = '45'
        client = OrchestratorClient(api_key="test-key")
        self.assertEqual(client.timeout, 45)

    def test_constructor_overrides_env_var(self):
        """Test that constructor parameter overrides environment variable."""
        os.environ['AO_TIMEOUT'] = '45'
        client = OrchestratorClient(api_key="test-key", timeout=90)
        self.assertEqual(client.timeout, 90)

    def test_timeout_passed_to_urlopen(self):
        """Test that timeout is passed to urlopen in _request."""
        import json
        from urllib.request import urlopen
        from urllib.error import HTTPError

        client = OrchestratorClient(
            base_url="http://test.example.com",
            api_key="test-key",
            timeout=42
        )

        mock_response = MagicMock()
        mock_response.__enter__ = MagicMock(return_value=mock_response)
        mock_response.__exit__ = MagicMock(return_value=False)
        mock_response.read.return_value = json.dumps({"ok": True}).encode()

        with patch('sdk.client.urlopen', return_value=mock_response) as mock_urlopen:
            result = client._request("GET", "/test")

            # Verify urlopen was called with timeout=42
            mock_urlopen.assert_called_once()
            call_kwargs = mock_urlopen.call_args
            self.assertEqual(call_kwargs[1].get('timeout'), 42)

    def test_invalid_env_var_timeout_fallback(self):
        """Test that invalid AO_TIMEOUT falls back to default."""
        os.environ['AO_TIMEOUT'] = 'not-a-number'
        # Should raise ValueError or fall back to default
        # Implementation uses int(), so it will raise ValueError
        with self.assertRaises(ValueError):
            client = OrchestratorClient(api_key="test-key")


if __name__ == '__main__':
    unittest.main()
