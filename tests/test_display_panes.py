"""Run with: python3 -m unittest discover tests"""

import contextlib
import io
import os
import random
import re
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import display_panes as dp

BG_REPLY = b"\x1b]11;rgb:aaaa/0000/3456\x1b\\"
FG_REPLY = b"\x1b]10;rgb:ffff/ffff/ffff\x1b\\"


def pane(n, x, y, width, height, focused=False):
    return {"pane_id": f"w1:p{n}", "focused": focused,
            "rect": {"x": x, "y": y, "width": width, "height": height}}


def render(panes, area, size, labels=dp.DEFAULT_LABELS, infos=None):
    """Draw to a cols x rows terminal; return the lines without styling, hint last."""
    out = io.StringIO()
    out.fileno = lambda: 1
    area = {"x": 0, "y": 0, "width": area[0], "height": area[1]}
    with mock.patch("os.get_terminal_size", return_value=os.terminal_size(size)), contextlib.redirect_stdout(out):
        dp.draw(panes, labels, area, infos or {})
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", out.getvalue()).split("\r\n")


def heading(label, cols=18):
    return render([pane(1, 0, 0, cols, 5, True)], (cols, 5), (cols, 6), infos={"w1:p1": {"label": label}})[0]


def split(rng, x, y, w, h, depth, gap):
    """Random splits like Herdr's, optionally with a gap and panes rounded down to nothing."""
    if depth and rng.random() < 0.8:
        ratio = rng.uniform(0.1, 0.9)
        if rng.random() < 0.5:
            k = round(w * ratio)
            return (split(rng, x, y, max(0, k - gap), h, depth - 1, gap)
                    + split(rng, x + k, y, w - k, h, depth - 1, gap))
        k = round(h * ratio)
        return (split(rng, x, y, w, max(0, k - gap), depth - 1, gap)
                + split(rng, x, y + k, w, h - k, depth - 1, gap))
    return [(x, y, w, h)]


class DrawTest(unittest.TestCase):
    def assert_keys(self, panes, area, size):
        lines = render(panes, area, size)
        body = "".join(lines[:-1])
        for key in dp.DEFAULT_LABELS[:len(panes)]:
            self.assertEqual(body.count(key.upper()), 1, f"key {key} in {area} {size}\n" + "\n".join(lines))
        self.assertLessEqual(max(map(dp.display_width, lines)), size[0])
        return lines

    def test_short_pane_keeps_its_key(self):
        self.assert_keys([pane(1, 0, 0, 80, 3), pane(2, 0, 3, 80, 12, True)], (80, 15), (61, 10))
        self.assert_keys([pane(1, 0, 0, 80, 2), pane(2, 0, 2, 80, 9, True)], (80, 11), (38, 6))

    def test_empty_pane_keeps_its_key(self):
        self.assert_keys([pane(1, 0, 0, 80, 4), pane(2, 0, 4, 80, 0), pane(3, 0, 4, 80, 16)], (80, 20), (61, 14))
        self.assert_keys([pane(1, 0, 0, 0, 20), pane(2, 0, 0, 80, 20)], (80, 20), (61, 14))

    def test_columns_with_different_splits_and_gaps(self):
        for gap in (0, 1):
            panes = []
            for x, heights in ((0, [2] * 10), (40, [3] + [2] * 7 + [3])):
                y = 0
                for height in heights:
                    last = y + height == 20
                    panes.append(pane(len(panes) + 1, x, y, 40, height - (0 if last else gap)))
                    y += height
            lines = self.assert_keys(panes, (80, 20), (61, 14))
            self.assertIn("─", lines[0])  # still a map, not the list

    def test_list_when_the_map_does_not_fit(self):
        lines = self.assert_keys([pane(i + 1, 0, i * 2, 80, 2, i == 1) for i in range(6)], (80, 12), (61, 4))
        self.assertIn("S ● w1:p2", lines[1])
        self.assert_keys([pane(i + 1, 0, i, 80, 1) for i in range(25)], (80, 25), (35, 4))

    def test_random_layouts(self):
        rng = random.Random(1)
        for _ in range(400):
            width, height, gap = rng.randint(30, 160), rng.randint(7, 50), rng.randint(0, 1)
            panes = [pane(i, *rect, focused=i == 0)
                     for i, rect in enumerate(split(rng, 0, 0, width, height, 4, gap))]
            size = (int(width * 0.8) - 2, max(3, int(height * 0.8) - 2))
            self.assert_keys(panes, (width, height), size)

    def test_panes_beyond_the_labels(self):
        panes = [pane(i + 1, i * 10, 0, 10, 6, i == 3) for i in range(4)]
        lines = render(panes, (40, 6), (37, 7), labels="as")
        self.assertIn("● p4", lines[0])
        self.assertLessEqual(len(lines[-1]), 37)

    def test_heading(self):
        self.assertIn("w1:p1 · QA ", heading("QA"))
        self.assertIn("w1:p1 · … ", heading("…"))
        for label in ("作業", "\u200b作業", "\u200c作業", "\u0301作業"):
            self.assertNotIn("·", heading(label), ascii(label))

    def test_width_of_decomposed_text_and_emoji(self):
        for label in ("か\u3099", "e\u0301", "⚠\ufe0f", "👩\u200d💻", "👍\U0001f3fd"):
            self.assertEqual(dp.display_width(heading(label, 40)), 40, ascii(label))
        self.assertEqual(dp.sanitize("⚠\ufe0f👩\u200d💻👍\U0001f3fd"), "⚠👩💻👍")

    def test_home_directory(self):
        with mock.patch.dict(os.environ, HOME="/Users/alice"):
            for cwd, shown in (("/Users/alice", "~"), ("/Users/alice/x", "~/x"), ("/Users/alice2/x", "/Users/alice2/x")):
                self.assertEqual(dp.describe({"cwd": cwd}), [shown])


class KeyTest(unittest.TestCase):
    def test_pane_for_key(self):
        for labels, key, expected in (("as", "s", 2), ("as", "S", 2), ("aA", "a", 1), ("aA", "A", 2), ("as", "x", None),
                                      ("Q", "q", None), ("ka", "\u212a", None), ("FL", "ﬂ", None), ("as", "", None)):
            self.assertEqual(dp.pane_for_key(key, labels, [1, 2]), expected, (labels, key))

    def test_keycaps(self):
        self.assertEqual([dp.keycap_text(c, "aAs1") for c in "aAs1"], ["a", "A", "S", "1"])

    def read(self, chunks, buf="", timeout=1.0):
        """read_key on a pipe fed with (delay, bytes) chunks."""
        r, w = os.pipe()

        def feed():
            for delay, data in chunks:
                time.sleep(delay)
                os.write(w, data)

        thread = threading.Thread(target=feed)
        thread.start()
        try:
            return dp.read_key(r, buf, timeout)
        finally:
            thread.join()
            os.close(r)
            os.close(w)

    def test_plain_keys(self):
        self.assertEqual(self.read([(0, b"s")]), "s")
        self.assertEqual(self.read([], buf="s"), "s")
        self.assertEqual(self.read([(0, b"\x1b")]), "\x1b")
        self.assertEqual(self.read([(0, b"\x1b[A")]), "\x1b")
        self.assertEqual(self.read([], timeout=0.05), "")

    def test_late_and_split_replies(self):
        replies = BG_REPLY + FG_REPLY
        self.assertEqual(self.read([(0.05, replies), (0.05, b"s")]), "s")
        for i in (9, 24, 49):  # inside the color, and before each final backslash
            self.assertEqual(self.read([(0, replies[:i]), (0.08, replies[i:]), (0.05, b"s")]), "s", i)

    def test_overlong_reply_is_not_a_key(self):
        self.assertEqual(self.read([(0, b"\x1b]11;rgb:" + b"a" * 500), (0.05, b"a\x07"), (0.05, b"s")]), "s")

    def test_deadline_under_constant_input(self):
        def replies():  # finite, so that a missing deadline fails instead of hanging
            for _ in range(500):
                time.sleep(0.001)
                yield BG_REPLY

        with mock.patch("select.select", return_value=([0], [], [])), mock.patch("os.read", side_effect=replies()):
            self.assertEqual(dp.read_key(0, "", 0.05), "")


if __name__ == "__main__":
    unittest.main()
