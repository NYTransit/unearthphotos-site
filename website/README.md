# UnEarth website

Static marketing site for `unearthphotos.app`, designed to deploy with GitHub Pages.

## Preview locally

```sh
python3 -m http.server 8000 --directory website
```

Open <http://localhost:8000>.

## Deploy

The `pages.yml` workflow uploads this directory and deploys it to GitHub Pages on pushes to `main`. In the repository's **Settings → Pages**, set **Source** to **GitHub Actions**. The included `CNAME` configures `unearthphotos.app`; point the domain's DNS records to GitHub Pages separately, then enable **Enforce HTTPS** after the certificate is issued.

The beta contact currently uses `hello@unearthphotos.app`. Confirm that mailbox or forwarding exists before launch.

## Brand assets

`assets/unearth-photos-wordmark.png` is a transparent-margin crop of the founder-supplied pixel-perfect PNG from `unearth-photos-logo-packet.tar.gz`. The artwork itself is unchanged. The app icon remains the favicon and supporting product mark; the wordmark is used in the centered header and footer.

`assets/unearth-photos-solid.svg` is the founder-supplied path-based mark from `Unearth-Photos-Solid-Logo.zip`. It is the active header and footer logo; no lettering, gradient, shadow, or geometry was modified.

`assets/hero-intelligence-v2.png` and `assets/search-flow-v2.png` are original generated campaign visuals created for the November 2026 dark-site redesign. They use the app icon only as a palette and motif reference: black and navy depth, emerald intelligence signals, silver surfaces, and a restrained gold sparkle. They contain no real customer photographs.

## Mac alpha downloads

The stable address is <https://unearthphotos.app/alpha-download/>. GitHub Pages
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

Pages checks the URL, name and GitHub asset digest before rendering a button.
It lists up to five builds in numeric order. Older releases disappear from this
page but remain on GitHub. For a recall, unpublish the GitHub release and check
the live page. Deleting an individual asset can require a manual workflow run.
Each release operation, website push and manual Pages run rebuilds the list.
Never publish a personal build or a private test file to test the workflow.

To preview locally, run `python3 -B -m unittest discover -s tools` and
`python3 -B tools/alpha_downloads.py` from a clean disposable checkout
with the GitHub CLI signed in, then serve the website folder. The render
step writes only to the deployment checkout. Commit the empty template.
