import unittest
from alpha_downloads import PAGE, REPO, newest, render


def fixture(number, version="0.1.0"):
    tag = f"mac-alpha-{version}-{number}"
    name = f"UnEarth-{version}-{number}.dmg"
    return {
        "tag_name": tag, "draft": False, "prerelease": True,
        "body": "Requires macOS 27.2 or later.\r\n\r\nSHA-256: " + "a"*64,
        "published_at": "2026-12-28T20:30:00Z",
        "assets": [dict(name=name, state="uploaded", size=1858494976, digest="sha256:" + "a"*64,
                        browser_download_url=f"https://github.com/{REPO}/releases/download/{tag}/{name}")],
    }


class Downloads(unittest.TestCase):
    def test_cleanup_survives_catalog_refresh(self):
        for releases in ([], [fixture(i) for i in range(1, 9)]):
            page = render(PAGE.read_text(), releases)
            self.assertEqual(page.count('href="/alpha-download/UnEarth-Cleanup.dmg"'), 1)
            self.assertIn('download="Reset-UnEarth.dmg">Download Reset UnEarth', page)
            self.assertIn('src="/alpha-download/reset.png"', page)
            self.assertGreater(page.index('id="cleanup"'), page.index("<!-- END RELEASES -->"))

    def test_order_cap_and_link(self):
        releases = [fixture(n) for n in (100, 11, 9, 101, 7, 10, 8)]
        self.assertEqual([b.number for b in newest(releases)], [101])
        page = render(PAGE.read_text(), releases)
        self.assertEqual(page.count('class="download"'), 1)
        self.assertNotIn("Build 100", page)
        self.assertEqual(page.count('class="new"'), 1)
        self.assertIn('Build 101 <span class="new">Latest', page)
        self.assertIn("macOS 27.2 or later · 1.86 GB", page)
        self.assertNotIn('class="empty"', page)
        self.assertNotIn("Build 8", page)

    def test_single_and_empty(self):
        raw = PAGE.read_text()
        populated = render(raw, [fixture(10)])
        self.assertEqual(render(populated, []), render(raw, []))
        self.assertEqual(render(populated, [fixture(10)]), populated)
        self.assertNotIn(".dmg\"", render(raw, []).split("<!-- BEGIN RELEASES -->")[1].split("<!-- END RELEASES -->")[0])
        self.assertIn('class="empty"', render(raw, []))
        self.assertNotIn("Oldest to newest", render(raw, [fixture(12)]))

    def test_no_foreign_draft_malformed_or_unconfirmed_installer(self):
        for field, value in [("draft", True), ("prerelease", False), ("published_at", None),
                             ("tag_name", "owner-2026122709"), ("body", "missing digest"),
                             ("body", '<img src=x onerror="bad()">'), ("assets", [])]:
            self.assertFalse(newest([{**fixture(10), field: value}]))
        for field, value in [("name", "Private.dmg"), ("state", "pending"), ("size", 0),
                             ("size", 2**31), ("digest", "sha256:" + "b"*64),
                             ("browser_download_url", "https://example.org/malware.dmg")]:
            obj = fixture(10)
            obj["assets"][0][field] = value
            self.assertFalse(newest([obj]))

    def test_changed_version_must_keep_incrementing(self):
        self.assertRaises(ValueError, newest, [fixture(10), fixture(10, "0.2.0")])
        self.assertEqual([b.number for b in newest([fixture(11, "0.2.0"),fixture(10)])],[11])

    def test_patch_order_and_stable_reset(self):
        releases = [fixture(4), fixture("4.1")]
        html = render(PAGE.read_text(), releases)
        self.assertIn('Build 4.1 <span class="new">Latest', html)
        self.assertIn('/mac-alpha-0.1.0-4.1/UnEarth-0.1.0-4.1.dmg"', html)
        self.assertEqual(html.count('class="build"'), 1)
        self.assertEqual(html.count('href="/alpha-download/UnEarth-Cleanup.dmg"'), 1)
        self.assertIn("Skip Reset UnEarth", html)
        self.assertNotIn('UnEarth-0.1.0-4.dmg', html)
        releases.extend([fixture("4.10"), fixture("4.9")])
        self.assertEqual(newest(releases)[0].label, "4.10")
        self.assertEqual(newest([fixture(5)] + releases)[0].label, "5")
        self.assertRaises(ValueError, newest, [fixture("4.1"), fixture("4.1", "0.1.1")])

    def test_six_fresh_install_and_separate_reset(self):
        html = render(PAGE.read_text(), [fixture(5), fixture(6)])
        self.assertIn("Explore Build 6", html)
        self.assertIn("Build 6 <span", html)
        self.assertNotIn("Explore Build 5", html)
        self.assertIn("Skip Reset UnEarth", html)
        self.assertIn("Clean install…", html)
        self.assertIn("Review Photos access…", html)
        self.assertIn("permanently deletes", html)
        self.assertEqual(html.count('href="/alpha-download/UnEarth-Cleanup.dmg"'), 1)
        self.assertEqual(html.count('/mac-alpha-0.1.0-6/UnEarth-0.1.0-6.dmg'), 1)

    def test_five_in_place_upgrade_and_separate_reset(self):
        html = render(PAGE.read_text(), [fixture("4.1"), fixture(5)])
        self.assertIn("UnEarth-0.1.0-5.dmg", html)
        self.assertNotIn("UnEarth-0.1.0-4.1.dmg", html)
        self.assertIn("Skip Reset UnEarth", html)
        self.assertIn("updated privacy notice", html)
        self.assertEqual(html.count('href="/alpha-download/UnEarth-Cleanup.dmg"'), 1)

    def test_malformed_or_incomplete_patch_is_never_listed(self):
        for value in ["4.", "4.0", "4.01", "04.1", "4.1.2", "4.100", "4x1"]:
            self.assertFalse(newest([fixture(value)]))
        entry = fixture("4.1")
        entry["assets"][0]["name"] = "UnEarth-0.1.0-4.dmg"
        self.assertEqual(newest([fixture(4), entry])[0].label, "4")

    def test_retracted_build_falls_off_list(self):
        builds = [fixture(n) for n in range(20, 27)]
        builds[-1]["draft"] = True
        builds[-2]["assets"] = []
        self.assertEqual([b.number for b in newest(builds)], [24])


if __name__ == "__main__":
    unittest.main()
