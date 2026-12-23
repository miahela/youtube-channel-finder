"""Offline tests. The Google client is replaced with fakes."""
import csv
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "youtube-channel-finder.py"
spec = importlib.util.spec_from_file_location("finder", SCRIPT)
finder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(finder)


def channel(subscribers):
    return {"items": [{
        "snippet": {"title": f"Channel {subscribers}"},
        "statistics": {"hiddenSubscriberCount": False, "subscriberCount": str(subscribers), "viewCount": "10"},
    }]}


class MainTests(unittest.TestCase):
    def run_main(self, channels, env=None):
        """Run main() against fake channels. Returns (rows, secrets_path, environment)."""
        youtube = mock.MagicMock()
        youtube.search().list().execute.return_value = {
            "items": [{"snippet": {"channelId": cid}} for cid in channels]
        }
        youtube.channels().list.side_effect = lambda part, id: mock.Mock(
            execute=mock.Mock(return_value=channels[id])
        )
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(os.environ, env or {}, clear=False), \
                mock.patch.object(finder.google_auth_oauthlib.flow.InstalledAppFlow,
                                  "from_client_secrets_file") as from_file, \
                mock.patch.object(finder.googleapiclient.discovery, "build", return_value=youtube), \
                mock.patch("builtins.print"):
            old_cwd = os.getcwd()
            os.chdir(tmp)
            try:
                finder.main("test")
                output = os.environ.get("YT_OUTPUT_FILE", "data.csv")
                with open(output, encoding="utf-8", newline="") as f:
                    rows = list(csv.reader(f))[1:]
                return rows, from_file.call_args.args[0], dict(os.environ)
            finally:
                os.chdir(old_cwd)

    def test_channel_lookup_without_items_is_skipped(self):
        # The API leaves "items" out when a channel lookup matches nothing.
        rows, _, _ = self.run_main({"gone": {"pageInfo": {"totalResults": 0}}, "ok": channel(5000)})
        self.assertEqual([row[0] for row in rows], ["Channel 5000"])

    def test_sign_in_asks_for_read_only_access(self):
        with mock.patch.object(finder.google_auth_oauthlib.flow.InstalledAppFlow,
                               "from_client_secrets_file", side_effect=SystemExit) as from_file, \
                self.assertRaises(SystemExit):
            finder.main("test")
        self.assertEqual(from_file.call_args.args[1], ["https://www.googleapis.com/auth/youtube.readonly"])

    def test_https_check_is_not_disabled(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            _, _, env = self.run_main({"ok": channel(5000)})
        self.assertNotIn("OAUTHLIB_INSECURE_TRANSPORT", env)

    def test_paths_and_range_come_from_the_environment(self):
        rows, secrets, _ = self.run_main(
            {"a": channel(100), "b": channel(5000)},
            env={"YT_CLIENT_SECRET_FILE": "my_secret.json", "YT_OUTPUT_FILE": "out.csv",
                 "YT_MIN_SUBSCRIBERS": "50", "YT_MAX_SUBSCRIBERS": "200"},
        )
        self.assertEqual(secrets, "my_secret.json")
        self.assertEqual([row[0] for row in rows], ["Channel 100"])


if __name__ == "__main__":
    unittest.main()
