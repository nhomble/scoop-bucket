import hashlib
import json
import unittest

from bump import BumpError, bump

BASE = "https://github.com/me/tool/releases/download"
MANIFEST = {
    "version": "0.1.0",
    "architecture": {
        "64bit": {
            "url": f"{BASE}/v0.1.0/tool-windows-amd64.exe#/tool.exe",
            "hash": "a" * 64,
        },
        "arm64": {"url": f"{BASE}/v0.1.0/tool-arm64.zip", "hash": "b" * 64},
    },
    "bin": "tool.exe",
}


def fetch(url):
    return url.encode()


def sha(url):
    return hashlib.sha256(url.encode()).hexdigest()


class BumpTest(unittest.TestCase):
    def test_updates_version_urls_and_hashes(self):
        out = json.loads(bump(json.dumps(MANIFEST), "v0.2.0", fetch))
        exe = f"{BASE}/v0.2.0/tool-windows-amd64.exe"
        zip_ = f"{BASE}/v0.2.0/tool-arm64.zip"
        self.assertEqual(out["version"], "0.2.0")
        self.assertEqual(
            out["architecture"],
            {
                "64bit": {"url": f"{exe}#/tool.exe", "hash": sha(exe)},
                "arm64": {"url": zip_, "hash": sha(zip_)},
            },
        )
        self.assertEqual(out["bin"], "tool.exe")

    def test_updates_top_level_url(self):
        url = f"{BASE}/v0.1.0/Tool.exe"
        text = json.dumps({"version": "0.1.0", "url": url, "hash": "a" * 64})
        out = json.loads(bump(text, "v0.2.0", fetch))
        self.assertEqual(out["url"], f"{BASE}/v0.2.0/Tool.exe")
        self.assertEqual(out["hash"], sha(out["url"]))

    def test_is_idempotent(self):
        once = bump(json.dumps(MANIFEST), "v0.2.0", fetch)
        self.assertEqual(bump(once, "v0.2.0", fetch), once)

    def test_rejects_empty_download(self):
        with self.assertRaisesRegex(BumpError, "empty download"):
            bump(json.dumps(MANIFEST), "v0.2.0", lambda url: b"")

    def test_rejects_bad_tags(self):
        for tag in ("0.2.0", "main", 'v0.2.0"; id #', "v0.2.0\n", ""):
            with self.subTest(tag=tag), self.assertRaisesRegex(BumpError, "tag"):
                bump(json.dumps(MANIFEST), tag, fetch)

    def test_rejects_bad_manifests(self):
        url = f"{BASE}/v0.1.0/tool.exe"
        cases = {
            "invalid JSON": "{",
            "no version": json.dumps({"url": url, "hash": "a"}),
            "no url": json.dumps({"version": "0.1.0"}),
            "no hash": json.dumps({"version": "0.1.0", "url": url}),
            "not a single": json.dumps(
                {"version": "0.1.0", "url": "https://example.com/x.exe", "hash": "a"}
            ),
        }
        for message, text in cases.items():
            with self.subTest(message), self.assertRaisesRegex(BumpError, message):
                bump(text, "v0.2.0", fetch)


if __name__ == "__main__":
    unittest.main()
