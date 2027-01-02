# web/ — the libretouch website

<https://libretouch.net> is built from this repository by
[`.github/workflows/pages.yml`](../.github/workflows/pages.yml) and has
these parts:

| Path | Source |
|---|---|
| `/` | `index.html`, `impressum.html`, `style.css`, `speaker.svg` and `logo.js` here, copied verbatim — hand-written, no framework, no build step |
| `/docs/` | [`docs/`](../docs) rendered by MkDocs with the Material theme, configured by `mkdocs.yml` here |
| `/manual/` | [`manual/`](../manual), the user manual, rendered in the same way, configured by `manual.yml`. `/docs/using/`, where it was before, leads there (`moved-manual.html`) |
| `/demo/` | the browser app with a simulated speaker, and a picture of it for the landing page, both built by libretouch-ctrl's `web` workflow |

Both halves share one palette. `style.css` holds it for the landing page, and
`overrides/assets/libretouch.css` remaps Material's colour variables to the same
values, so the two do not drift apart visually. Keep them in step. Both are dark
unconditionally: there is no light scheme, no toggle, and no
`prefers-color-scheme` switching.

The documentation lives next to the code it documents rather than in a separate
site repository, so a change and its documentation ship in the same commit.

## Building it locally

```sh
pip install "mkdocs==1.6.1" "mkdocs-material==9.6.21"

mkdocs build -f web/mkdocs.yml -d "$PWD/_site/docs"
mkdocs build -f web/manual.yml -d "$PWD/_site/manual"
install -D -m 0644 web/moved-manual.html _site/docs/using/index.html
install -m 0644 web/index.html web/impressum.html web/style.css web/speaker.svg web/logo.js web/CNAME _site/
install -D -m 0644 -t _site/wifi web/wifi/*
mkdir -p _site/demo
curl -fL https://github.com/libretouch/libretouch-ctrl/releases/download/web-latest/libretouch-demo.tar.gz \
  | tar -xz -C _site/demo
python3 web/checklinks.py _site
```

Then serve the result. Opening `_site/index.html` from the filesystem gets you
the landing page, but not much further: MkDocs gives every page a directory URL
(`/docs/build/`), and `file://` will not serve a directory's `index.html`. A
static server does:

```sh
python3 -m http.server -d _site 8000
```

For iterating on the documentation alone, `mkdocs serve -f web/mkdocs.yml`
gives live reload at <http://localhost:8000>, without the landing page.

`impressum.html` is the provider identification German law asks for. It has to
be reachable from every page: the landing page and the footer of the
documentation link to it.

The demo comes from `web/src/demo/` in libretouch-ctrl. To see a change before
it is published there, run `npm run build:demo` and `npm run picture` and copy
`dist-demo/` to `_site/demo/`. The website takes the latest demo whenever it is
built, which is at least once a week.

`_site/` is generated and git-ignored.

## Why it is built this way

**GitHub Actions rather than GitHub's built-in Jekyll.** The built-in build
initialises submodules, and this repository has twelve holding some 550 MB of
Yocto layers that contribute nothing to the site. `actions/checkout` skips
submodules by default.

**`mkdocs.yml` sets `strict: true`.** The documentation pages link to each
other by relative `.md` path; MkDocs rewrites those to the built URLs, and
strict mode turns a stale link into a failed build rather than a published 404.

**`checklinks.py` runs afterwards** because strict mode only sees links between
pages MkDocs itself rendered. It cannot see the landing page, or the absolute
`/docs/...` paths MkDocs writes into `404.html`. The script walks the finished
site and checks every internal `href`/`src`, including heading anchors — MkDocs
does not slugify headings exactly as GitHub does, so an anchor that works when
reading the Markdown on GitHub is not guaranteed to work once rendered.

The MkDocs versions are pinned: Material's maintainers have announced that
MkDocs 2.0 removes the plugin and theming systems with no migration path.
