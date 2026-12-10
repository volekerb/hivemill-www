# hivemill-www

Static site for hivemill.dev. GitHub Actions stages the marketing pages, generates the real product demo with fictional data, tests the resulting site, and publishes it through GitHub Pages. Runtime remains native HTML/CSS/JavaScript; no application server or frontend bundle is needed.

## Preview the redesign

Build and preview the same artifact used in production:

```sh
python3 -m venv .local/venv
.local/venv/bin/python -m pip install -r requirements-dev.txt
git clone https://github.com/volekerb/hivemill .local/demo-source
git -C .local/demo-source checkout --detach "$(python3 -c 'import json; print(json.load(open("demo/source.json"))["sha"])')"
.local/venv/bin/python tools/build_site.py --factory .local/demo-source
python3 -m http.server 18440 --bind 127.0.0.1 --directory build/site
```

Open `http://127.0.0.1:18440/`. Re-run the build after editing source files. The build replaces only `build/site`, and leaves the last successful artifact intact if generation fails.

- `/`: the redesigned B2B homepage, customer workflow examples and developer catalog entry.
- `/demo/`: the actual dashboard exported with fictional demo data. Goals, tasks, resources, usage, alerts, selected filters and themes are browsable. No live factory is connected and no agents run. Some compound filters and fictional external PR links are unavailable and labeled accordingly.
- `/catalog/`: searchable developer library with concise component rows and individual installation/reference pages.
- `/factories/what/`: how the runner works, including the boundary between your machine and model providers.
- `/guides/install/`, `/guides/ask-to-merge/`, `/guides/watch/`, `/guides/clean/`: installation, a worked delivery example, monitoring, and the built-in disk cleanup. Existing guide URLs remain available.
- `/factories/who-merges/`: the judge, the mechanical merge checks and an interactive example of the merge decision.
- `/blog/`: field data and notes from operating Hivemill factories, one article per directory.
- `/work-with-me/`: a scoped implementation and pilot path.
- `/film/`: a silent, approximately 30-second product film with seekable chapters. The full film plays on request.

To add a blog post, create `blog/<slug>/index.html` (copy the head and header from an existing article), add its entry to `blog/index.html`, then run `python3 tools/site_metadata.py --write`. `tests/test_blog.py` checks that every post is linked from the index, has a `<time datetime>` and exactly one `h1`.

Hivemill is an open-source, self-hosted AI software factory built on [Herdr](https://herdr.dev), powered by Claude Code. The planner, task agents and judge do the AI work; a deterministic Go framework coordinates execution, enforces budget and resource limits, records logs and prompts for debugging, and manages recovery and cleanup. The demo and responsive console screenshots come from the v0.6.0 Go console, with fictional data. Cost estimates are not invoices. Historical Herdr desktop panels remain reference material; the monitoring guide labels them explicitly.

The `site` workflow builds and tests every pull request. Only a push or manual workflow run on `main` deploys `build/site` to https://hivemill.dev/. Pull requests and scheduled checks never deploy.

GitHub Pages uses **GitHub Actions** as its deployment source, with the existing `hivemill.dev` custom domain. Generated demo pages are deployment output and are not committed to `main`.

## Design and assets

- `assets/css/factory.css`: new typography, amber and graphite brand treatment, shared navigation, responsive layouts and light/dark themes.
- `assets/js/factory.js`: workflow playback, business story selection, theme control, product image inspection and interactive real-dashboard previews. Motion respects reduced-motion preferences; content remains available without JavaScript.
- `assets/brand/`: Higgsfield industrial imagery, original masters and the product film. `SOURCES.json` records generation IDs and capture provenance. Generated imagery is a brand metaphor; product screenshots preserve the real interface.
- `tools/render_promo.py`: local film renderer using Pillow, fonttools with Brotli and imageio-ffmpeg. Install these optional authoring dependencies in a virtual environment, then run `python tools/render_promo.py`. Re-rendering locally consumes no credits. Its five-second Higgsfield source shot used 80 credits once; the source is reused for the opening and closing. Product captures stay fixed between crossfades to avoid camera jitter. Captures use fictional data; the film has no audio.

## Refresh the demo

`demo/source.json` pins the released Go renderer independently of the catalog source. The build compiles an isolated test server using the release’s own console screenshot fixtures and production handlers, then exports its native HTML. No caller credentials or live factory configuration are inherited, and the server is stopped after export. Go's version is read from the pinned source module.

The static demo supports navigation, selected single filters, disclosures, and local light/dark themes. Custom form submissions, owner actions, API links and fictional PR destinations are unavailable; the page says so. Old primary resources, tokens, agents and throughput URLs open their current equivalents. Deep URLs from the retired 800-page Python demo are not retained.

To update, review the release pin, rebuild, and validate every exported link plus the route count. Run `python3 tools/export_demo.py --factory PATH --out FRESH_DIRECTORY` to export independently. No database or running factory is deployed.

## Validation

After building, run `.local/venv/bin/python -m unittest discover -s tests`. Demo checks read `build/site` by default; set `SITE_ROOT` to inspect another complete artifact. Missing output fails instead of silently skipping checks. The suite validates the existing route contract, every demo link and asset, public-page packaging, source exclusions, font paths, theme isolation, honest labels, and unavailable fictional PR destinations.

Set `HIVEMILL_SOURCE` to a clean checkout at `catalog/catalog.json`’s source SHA to include the factory public-text guard. CI checks out the catalog and demo pins separately, runs the full suite, checks catalog output, and verifies all snippet references before publishing. Regenerate catalog pages with `python3 tools/catalog.py render --out catalog/index.html` after editing either catalog template or the generator.

## Search metadata and page copy

Each page owns its visible copy, title and description. `tools/site_metadata.py` derives canonical URLs, social previews and the supported structured data from those facts. After changing a title or description, run:

```sh
python3 tools/site_metadata.py --write
python3 tools/site_metadata.py --check
```

Catalog summaries belong in `catalog/overrides.json`; keep the pinned prompts and source instructions intact. Rebuild the catalog from its pinned source and render its pages after changing those summaries. The catalog renderer uses the same metadata helper as the editorial pages.

The build rejects stale metadata, excludes catalog source templates from the public artifact, and generates `sitemap.xml` and `robots.txt` inside `build/site`. The sitemap includes only the intended marketing and reference pages. The fictional demo remains crawlable so search engines can read its `noindex` directive, and its demo route variants are excluded from the sitemap. Search and training crawler access remain unchanged. No special AI crawler file, fabricated review markup or guaranteed search ranking is implied.

## Existing foundation

- `assets/css/v2.css`: tokens (color, type, spacing, motion), light and dark, and the class names pages share. The class list is at the top of the file.
- `assets/js/motion.js`: scroll reveals and the pipeline piece. Transform and opacity only. It does nothing under `prefers-reduced-motion: reduce`; every page is complete with JS off.
- `assets/icons/icons.svg`: one stroke icon set (`currentColor`).
- `assets/fonts/`: self-hosted Bricolage Grotesque and Instrument Sans (SIL OFL), `font-display: swap`, metric-matched fallbacks.
- `assets/img/`: WebP and PNG derivatives of real Hivemill screenshots. Capture and rebuild: see `docs/screenshots.md`. `assets/img/SOURCES.json` records the source repo, commit, path and sha256 for every WebP and PNG file. `factory-motion-v060-v3-1080p.gif` and `assets/media/factory-motion-v060-v3-1080p.mp4` are 28-second 1920×1080 walkthroughs composed from the reviewed native demo captures; the poster is the settled opening title. The homepage restores the factory illustration and places the smaller MP4 in a dedicated section with native playback controls. The film page also offers the GIF.
- Runtime remains native HTML/CSS/JavaScript with no framework bundle. The homepage console tour is a GIF of about 5.2 MB, fetched only after the page has loaded. With reduced motion, data saving or no JavaScript, its still frame of under 200 KB is shown instead; the visitor can stop or play the tour. The full film is not preloaded. Generated demo pages are fetched individually, never as a single payload.
- `assets/css/editorial.css`: shared guide, explainer and implementation-page layouts. All public pages use the same brand and navigation.
- Product WebP derivatives use lossless compression, with the original PNG pixels retained. The homepage product showcase renders the actual interface, so text stays sharp at any screen density. Small Herdr panels retain their native capture resolution.
