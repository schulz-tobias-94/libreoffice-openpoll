"""Pure Python tests; no GUI, UNO server or network needed."""
import unittest
from openpoll_linux import overlay_geometry, valid_url


class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.state = dict(PageWidth=28000, PageHeight=15750,
                          X=2800, Y=3150, Width=22400, Height=11025)

    def test_tested_xephyr_geometry(self):
        self.assertEqual(overlay_geometry(self.state, (0, 0, 1600, 900)),
                         (160, 180, 1280, 630))

    def test_letterboxing_and_offset(self):
        self.assertEqual(overlay_geometry(self.state, (100, 50, 1600, 1000)),
                         (260, 280, 1280, 630))

    def test_clip_to_slide(self):
        self.state.update(X=-2800, Width=5600)
        self.assertEqual(overlay_geometry(self.state, (0, 0, 1600, 900)),
                         (0, 180, 160, 630))

    def test_invalid_page_size(self):
        self.state["PageWidth"] = 0
        with self.assertRaises(ValueError):
            overlay_geometry(self.state, (0, 0, 1600, 900))


class UrlTests(unittest.TestCase):
    def test_accept_result_url(self):
        self.assertTrue(valid_url("https://directpoll.com/r?EXAMPLE"))

    def test_reject_invalid_urls(self):
        for url in (None, "", "http://directpoll.com/r?EXAMPLE",
                    "https://directpoll.com.evil.example/r?EXAMPLE",
                    "https://directpoll.com@evil.example/r?EXAMPLE",
                    "https://directpoll.com/r?EX AMP LE",
                    "https://directpoll.com/r", "https://directpoll.com/v?EXAMPLE"):
            with self.subTest(url=url):
                self.assertFalse(valid_url(url))


if __name__ == "__main__":
    unittest.main()
