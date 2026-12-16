# keepsharp-site

Public site for the KeepSharp iOS app: https://keepsharp.app (Cloudflare Pages project `keepsharp`).

- Home, Support (`/support/`, App Store support URL) and Privacy Policy (`/privacy/`, App Store privacy URL) in the app's 30 languages. English at `/`, others at `/<lang>/` (e.g. `/tr/`).
- English pages send a first-time visitor to their browser's language; picking a language in the menu is remembered.
- Generated: edit `src/build.py`, `src/i18n/site/<lang>.json` or `assets/site.css`, then run `python3 src/build.py` and commit the output.
- `src/i18n/app.json` holds strings copied from the app's `Localizable.xcstrings` (game names, settings, privacy sections). Refresh it when the app's text changes.
- App screenshots go in `assets/screens/<lang>/home.webp`; the hero shows them automatically (falls back to English, then to the drawn board).
- Merging does not deploy. Deploy by hand: build, then upload the public files (everything except `.github`, `src`, `scripts`, `README.md`, `DESIGN.md`, `.gitignore`) as a zip in the Cloudflare Pages dashboard (keepsharp > Create deployment > Production). No automated deploy.
- `_redirects` (Cloudflare Pages) keeps old links working, e.g. `/games/grid-memory/` → `/games/grid-recall/` after the English rename. It is part of the upload.
- The download button links to https://apps.apple.com/app/id6843934398 (`APP_STORE` in `src/build.py`); Safari also shows Apple's Smart App Banner from the `apple-itunes-app` meta tag.
- Copy rules: no health or performance claims; run `scripts/check-copy.sh`. Design: `DESIGN.md`.
