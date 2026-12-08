import json
import unittest
from unittest.mock import patch

from scripts import t24_pin_dry_run as t24


class Response:
    def __init__(self, payload):
        self.payload = payload
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self):
        return json.dumps(self.payload).encode()


class T24DryRunTests(unittest.TestCase):
    def test_short_sha_and_annotated_tag_match(self):
        full = "915412ff23e8b7659517e607487dbeae018f2934"
        tag_object = "e274593ecfcbcdc39c8f034978d84614cebcb71d"
        responses = [
            {"sha": full},
            {"object": {"type": "tag", "sha": tag_object}},
            {"object": {"type": "commit", "sha": full}},
        ]
        def opener(request, timeout=20):
            return Response(responses.pop(0))
        result = t24.inspect("github/codeql-action", "915412ff23e8", "v4.39.5", "token", opener)
        self.assertEqual(result["verdict"], "RESOLVED_AND_TAG_MATCH")
        self.assertTrue(result["read_only"])

    def test_resolved_short_sha_but_tag_mismatch(self):
        commit = "3a2844b7e9c422d3c10d287c895573f7108da1b3"
        tag_commit = "f28e40c7f34bde8b3046d885e986cb6290c5673b"
        responses = [
            {"sha": commit},
            {"object": {"type": "commit", "sha": tag_commit}},
        ]
        def opener(request, timeout=20):
            return Response(responses.pop(0))
        result = t24.inspect("actions/github-script", "3a2844b7e9c4", "v7.1.0", "token", opener)
        self.assertEqual(result["verdict"], "RESOLVED_BUT_TAG_MISMATCH")

    def test_api_404_is_unverified_not_false_left_pin(self):
        import urllib.error
        def opener(request, timeout=20):
            raise urllib.error.HTTPError(request.full_url, 404, "Not Found", {}, None)
        with self.assertRaises(t24.ApiError):
            t24.inspect("owner/repo", "deadbee1234", "v1.2.3", "token", opener)

    def test_rejects_non_exact_tag(self):
        with self.assertRaises(ValueError):
            t24.inspect("owner/repo", "0123456789ab", "v4", "token", lambda *a, **k: None)

    def test_rejects_non_sha_ref(self):
        with self.assertRaises(ValueError):
            t24.inspect("owner/repo", "main", "v1.2.3", "token", lambda *a, **k: None)


if __name__ == "__main__":
    unittest.main()
