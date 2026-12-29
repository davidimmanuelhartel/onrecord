from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest

from research.marcus_feed import STREAMS, capture, parse_entry, read_csv


class MarcusFeedTests(unittest.TestCase):
    now = datetime(2026, 12, 29, tzinfo=timezone.utc)

    def entry(self, stream, slug="post", body="<p>It will take more than a decade.</p>"):
        url = "https://garymarcus.substack.com/p/" + slug
        return dict(author="Gary Marcus", originId=url, alternate=[dict(href=url)],
                    origin=dict(streamId=stream), published=1798460000000,
                    title="Title", content=dict(content=body))

    def test_attribution_and_time(self):
        for changes in (dict(author="Guest"), dict(originId="https://example.com/p/post"),
                        dict(canonicalUrl="https://other.invalid"), dict(published=1900000000000)):
            with self.assertRaises(ValueError):
                parse_entry(self.entry(STREAMS[0]) | changes, STREAMS[0], self.now)

    def test_teaser_and_quotations(self):
        entry = self.entry(STREAMS[0], body=(
            "<blockquote>Someone else will launch next week.</blockquote>"
            "<p>It will take more than a decade.</p><p><a>Read more</a></p>"))
        post = parse_entry(entry, STREAMS[0], self.now)
        self.assertTrue(post["partial"])
        self.assertEqual(len(post["snippets"]), 1)
        self.assertTrue(next(iter(post["snippets"].values()))["timed"])

    def test_incremental_capture(self):
        with tempfile.TemporaryDirectory() as path:
            project = Path(path)
            out = project / "out"
            (project / "queue.json").write_text('{"entries":{}}')
            (project / "dataset.json").write_text('{"data":[]}')
            (project / "watchlist.csv").write_text(
                "speaker,excerpt\nGary Marcus,It will take more than a decade!\n")

            def fetch(stream):
                return dict(id=stream, items=[self.entry(stream)])
            first = capture(project, out, fetch, self.now)
            self.assertEqual((first["new_posts"], first["new_signals"]), (1, 0))
            self.assertEqual(read_csv(out / "signals.csv")[0]["exact_match"], "watchlist")
            self.assertEqual(capture(project, out, fetch, self.now)["new_posts"], 0)

            def partial(stream):
                if stream == STREAMS[0]:
                    raise OSError("down")
                return dict(id=stream, items=[self.entry(stream, "two", "<p>At the open.</p>")])
            result = capture(project, out, partial, self.now)
            self.assertEqual(result["archived"], 2)
            self.assertEqual(result["new_signals"], 1)
            self.assertEqual(result["window_overlap"], 0)
            self.assertTrue(any("No overlap" in issue for issue in result["errors"]))
            self.assertTrue(any("down" in issue for issue in result["errors"]))
            before = (out / "archive.json").read_bytes()
            result = capture(project, out, lambda s: {}, self.now)
            self.assertEqual(result["retrieved"], 0)
            self.assertEqual((out / "archive.json").read_bytes(), before)
