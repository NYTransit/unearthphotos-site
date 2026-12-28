"""Update the public site from a fresh checkout, then deploy just that SHA to Render."""
import argparse
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from urllib.request import urlopen

from alpha_downloads import REPO, newest, published, render

ORIGIN = f"https://github.com/{REPO}"
SITE = "https://unearthphotos.app"
FILE = Path("website/alpha-download/index.html")


def trigger_render(sha):
    """Runs in a dedicated child. Never pass the Render credential on to Git tools."""
    if not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("Invalid commit")

    def api(path, data=None):
        conn = http.client.HTTPSConnection("api.render.com", timeout=25)
        conn.request("POST" if data else "GET", "/v1/" + path,
                     json.dumps(data) if data else None,
                     {"Authorization": "Bearer " + os.environ["RENDER_API_KEY"],
                      "Accept": "application/json", "Content-Type": "application/json"})
        reply = conn.getresponse()
        if reply.status not in (200, 201, 202):
            raise RuntimeError(f"Render returned {reply.status}")
        return json.loads(reply.read())

    sites = [v["service"] for v in api("services?name=unearthphotos-site&limit=50")
             if v["service"]["name"] == "unearthphotos-site"]
    if len(sites) != 1:
        raise RuntimeError("Expected one UnEarth site")
    site = sites[0]
    service = "services/" + site["id"]
    if (site["type"] != "static_site" or site["branch"] != "main"
            or site["repo"].removesuffix(".git") != ORIGIN
            or site["serviceDetails"]["publishPath"] != "website"
            or not any(c["customDomain"]["name"] == "unearthphotos.app"
                       for c in api(service + "/custom-domains"))):
        raise RuntimeError("Unexpected deployment target")
    url = service + "/deploys"
    last = api(url + "?limit=1")[0]["deploy"]
    if last["commit"]["id"] == sha and last["status"] not in ("build_failed", "canceled", "update_failed"):
        print("Render already has this commit", last["status"])
        return
    if last["status"] not in ("live", "build_failed", "canceled", "update_failed"):
        raise RuntimeError("Another deployment is in progress")
    print("Render", api(url, {"commitId": sha})["status"])


def sync(helper, expected=None):
    if not helper.is_file():
        raise ValueError("Provide the path to the local Studio credential helper")
    with TemporaryDirectory() as tmp:
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=tmp, text=True, timeout=120).strip()

        git("clone", "--quiet", "--depth=1", "--branch", "main", ORIGIN + ".git", ".")
        page = Path(tmp) / FILE
        original = page.read_text(encoding="utf-8")
        releases = published()
        builds = newest(releases)
        if expected and (not builds or builds[-1].number != expected):
            raise RuntimeError("Latest release has not passed the website checks yet")
        html = render(original, releases)
        if html != original:
            page.write_text(html, encoding="utf-8")
            git("add", str(FILE))
            git("commit", "-m", "Refresh available Mac alpha downloads", "--", str(FILE))
            git("push", "origin", "HEAD:main")
        sha = git("rev-parse", "HEAD")
        if sha != git("ls-remote", "origin", "refs/heads/main").split()[0]:
            raise RuntimeError("Site changed during publication. Run the sync again.")
        subprocess.run([sys.executable, str(helper), "run", "render", "--", sys.executable,
                        "-E", "-s", str(Path(__file__).resolve()), "--render-commit", sha], check=True)
    for delay in (0, 8, 15, 30, 60, 120):
        time.sleep(delay)
        with urlopen(SITE + "/alpha-download/", timeout=20) as response:
            if response.read() == html.encode("utf-8"):
                print("Verified", response.url, [b.number for b in builds])
                return
    raise RuntimeError("Public page does not yet match the generated catalog")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--studio-helper", type=Path)
    mode.add_argument("--render-commit", help=argparse.SUPPRESS)
    cli.add_argument("--expect-build", type=int)
    args = cli.parse_args()
    if args.render_commit:
        trigger_render(args.render_commit)
    else:
        sync(args.studio_helper, args.expect_build)
