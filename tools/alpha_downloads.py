"""Render only the newest published Mac alpha installer from this site's Releases."""
from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess

REPO = "NYTransit/unearthphotos-site"
PAGE = Path(__file__).resolve().parents[1] / "website" / "alpha-download" / "index.html"
TAG = re.compile(r"mac-alpha-([0-9]+\.[0-9]+\.[0-9]+)-([1-9][0-9]{0,9}(?:\.[1-9][0-9]?)?)")
START = "<!-- BEGIN RELEASES -->"
END = "<!-- END RELEASES -->"


@dataclass(frozen=True)
class Build:
    number: int
    version: str
    published: str
    minimum: str
    size: int
    url: str
    patch: int = 0

    @property
    def label(self):
        return f"{self.number}.{self.patch}" if self.patch else str(self.number)


def approved_build(release):
    """Publishers sign off on the DMG before creating this public prerelease."""
    m = TAG.fullmatch(release.get("tag_name") or "")
    if not m or release.get("draft") is not False or release.get("prerelease") is not True:
        return None
    version, number = m.groups()
    name = f"UnEarth-{version}-{number}.dmg"
    url = f"https://github.com/{REPO}/releases/download/{m[0]}/{name}"
    assets = [a for a in release.get("assets", []) if a.get("name") == name and a.get("state") == "uploaded"]
    if len(assets) != 1 or assets[0].get("browser_download_url") != url:
        return None
    asset = assets[0]
    size = asset.get("size")
    if type(size) is not int or not 0 < size < 2**31:
        return None
    notes = (release.get("body") or "").replace("\r\n", "\n")
    minimum = re.search(r"^Requires macOS ([0-9]{1,2}\.[0-9]{1,2}(?:\.[0-9]{1,2})?) or later\.$", notes, re.M)
    proof = re.search(r"^SHA-256: ([0-9a-f]{64})$", notes, re.M)
    if not minimum or not proof or asset.get("digest") != "sha256:" + proof[1]:
        return None
    try:
        published = datetime.strptime(release["published_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%b %-d, %Y")
    except (KeyError, TypeError, ValueError):
        return None
    major, _, patch = number.partition(".")
    return Build(int(major), version, published, minimum[1], size, url, int(patch or "0"))


def newest(releases):
    by_number = {}
    for release in releases:
        build = approved_build(release)
        if build is None:
            continue
        key = (build.number, build.patch)
        if key in by_number and by_number[key] != build:
            raise ValueError("Two releases claim the same Mac alpha build number")
        by_number[key] = build
    return [by_number[max(by_number)]] if by_number else []


def render(template, releases):
    if template.count(START) != 1 or template.count(END) != 1:
        raise ValueError("Expected one downloads section")
    builds = newest(releases)
    top, body = template.split(START)
    _, bottom = body.split(END)
    if not builds:
        return top + START + '''
      <div class="empty">
        <h2>We’re getting the first download ready.</h2>
        <p>When the Mac alpha is ready to share, you’ll find it here. Already invited? Keep this link.</p>
      </div>
      ''' + END + bottom
    parts = [top + START]
    parts.append('      <ol class="builds" aria-label="Mac alpha builds">')
    for build in builds:
        latest = ' <span class="new">Latest</span>' if build == builds[-1] else ''
        anchor = ' id="latest"' if latest else ''
        parts.append(f'''        <li class="build"{anchor}>
          <div>
            <h2>Version {build.version} · Build {build.label}{latest}</h2>
            <p>{build.published} · macOS {build.minimum} or later · {build.size / 1e9:.2f} GB</p>
          </div>
          <a class="download" href="{build.url}" aria-label="Download DMG for build {build.label}">
            <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/></svg>
            Download DMG
          </a>
        </li>''')
    return '\n'.join(parts + ['      </ol>', '      ' + END + bottom])


def published():
    data = subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", f"repos/{REPO}/releases?per_page=100"
    ], timeout=90)
    return [r for page in json.loads(data) for r in page]


def main():
    releases = published()
    output = render(PAGE.read_text(encoding="utf-8"), releases)
    PAGE.write_text(output, encoding="utf-8")
    print("Mac alpha builds listed:", [b.label for b in newest(releases)])


if __name__ == "__main__":
    main()
