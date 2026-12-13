# keepsharp-site

Public site for the KeepSharp iOS app: https://keepsharp.app (Cloudflare Pages project `keepsharp`).

- Home, Support (`/support/`, App Store support URL) and Privacy Policy (`/privacy/`, App Store privacy URL) in the app's 30 languages. English at `/`, others at `/<lang>/` (e.g. `/tr/`).
- English pages send a first-time visitor to their browser's language; picking a language in the menu is remembered.
- Generated: edit `src/build.py`, `src/i18n/site/<lang>.json` or `assets/site.css`, then run `python3 src/build.py` and commit the output.
- `src/i18n/app.json` holds strings copied from the app's `Localizable.xcstrings` (game names, settings, privacy sections). Refresh it when the app's text changes.
- App screenshots go in `assets/screens/<lang>/home.webp`; the hero shows them automatically (falls back to English, then to the drawn board).
  The live site has screenshots (at least `en` and `tr`) that are not committed here yet. Copy `assets/screens/` into the repo, or build on the machine that has them, before deploying; a build without them drops the phone pictures from the home pages.
- Deploy: every push to `main` uploads the site to Cloudflare Pages (`.github/workflows/deploy.yml`, Ubuntu runner). It needs the `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` repository secrets, and it stops if `assets/screens/` is missing. It can also be run by hand from the Actions tab.
- Copy rules: no health or performance claims; run `scripts/check-copy.sh`. Design: `DESIGN.md`.
