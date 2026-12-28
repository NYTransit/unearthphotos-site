# UnEarth website

Static marketing site for `unearthphotos.app`, served by Render from the website folder on main.

## Preview locally

```sh
python3 -m http.server 8000 --directory website
```

Open <http://localhost:8000>.

## Deploy

Render serves the apex and www domains. The Render service is
`unearthphotos-site`. A green Pages run alone does not verify a production
deploy. Compare the Render commit and the public page with the expected HTML.
Do not change DNS or use a project backend for the static site.

The beta contact currently uses `hello@unearthphotos.app`. Confirm that mailbox or forwarding exists before launch.

## Brand assets

`assets/unearth-photos-wordmark.png` is a transparent-margin crop of the founder-supplied pixel-perfect PNG from `unearth-photos-logo-packet.tar.gz`. The artwork itself is unchanged. The app icon remains the favicon and supporting product mark; the wordmark is used in the centered header and footer.

`assets/unearth-photos-solid.svg` is the founder-supplied path-based mark from `Unearth-Photos-Solid-Logo.zip`. It is the active header and footer logo; no lettering, gradient, shadow, or geometry was modified.

`assets/hero-intelligence-v2.png` and `assets/search-flow-v2.png` are original generated campaign visuals created for the November 2026 dark-site redesign. They use the app icon only as a palette and motif reference: black and navy depth, emerald intelligence signals, silver surfaces, and a restrained gold sparkle. They contain no real customer photographs.

## Mac alpha downloads

The stable address is <https://unearthphotos.app/alpha-download/>. The release tool
builds it from the public prereleases of this website repository. The app
source stays in the Mac repository. Installer files stay out of Git and Pages.
No Tailscale connection or account is required by visitors. Anyone with the
link can get the files. Search-engine exclusion provides no access control.

Use the Mac release publisher after package review and approval. Publish
each version under a new positive build number, including after the app version
changes. The tag format is `mac-alpha-VERSION-NUMBER`. The single Mac asset
is named `UnEarth-VERSION-NUMBER.dmg`. The notes include these two lines
with the real minimum OS and the SHA-256 of the final stapled disk image.

```text
Requires macOS 27.2 or later.
SHA-256: <64 lowercase hexadecimal digits>
```

The renderer checks the URL, name and GitHub asset digest before rendering a button.
It lists up to five builds in numeric order. Older releases disappear from this
page but remain on GitHub. For a recall, unpublish the release and sync again.
The public DMG is a GitHub Release asset. The site lists the latest five
and keeps each historical release intact.

The Mac alpha publisher runs the sync after a release. To resync the live
site independently, set `STUDIO_HELPER` to the **path** of the local
Studio credential helper and run this command from the site checkout.

```sh
python3 -B tools/sync_alpha_downloads.py --studio-helper "$STUDIO_HELPER"
```

The sync uses a clean checkout and the GitHub CLI. It updates just the
downloads section on main, requests a Render deploy for the same commit and
compares the live HTML with the expected page. No secret goes in the site.
GitHub Pages deploys from the catalog commit on main. After a manual release change, rerun the catalog sync. Release tags cannot deploy Pages.

To preview locally, run `python3 -B -m unittest discover -s tools` and
`python3 -B tools/alpha_downloads.py` in a disposable checkout with GitHub CLI
signed in. Then serve the website folder. Never publish a private build or
a synthetic installer to test the workflow.

### Mac Cleanup

The stable link is /alpha-download/UnEarth-Cleanup.dmg. Replace that file only with the signed, stapled and verified output of the Mac repository's tooling/cleanup/package.sh. Keep the Cleanup section outside the generated releases list. After deployment compare the public file SHA-256 to the local signed file.
