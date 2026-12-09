# KeepSharp site: design

Warm, calm and large. The site should feel like the app icon: a memory board on a sunny yellow, navy tiles, one coral star. Built for adults 50+ and the family members who set the app up for them.

References studied (patterns only, nothing copied): Headspace and Campsite (warm cream canvas, one strong brand color), Foodnoms and Tapbots (app-led hero with the product as the picture), Micro (soft pastel blocks for groups).

## Tokens (assets/site.css)
| Role | Light | Dark |
|---|---|---|
| Canvas | `#fff8ec` cream | `#0b1b33` navy night |
| Surface | `#ffffff` | `#142a4c` |
| Text | `#0e2442` | `#f4efe6` |
| Muted text | `#4d5868` | `#bdc6d3` |
| Brand navy (buttons, family band) | `#023163` | |
| Brand yellow (board, chips, dark-mode button) | `#fdc755` | |
| Coral (star, decoration only: not for text) | `#fe755f` | |
| Group washes | yellow `#fff0c7`, coral `#ffe4dc`, sky `#dfecfa`, mint `#dcf2e6`, lilac `#ebe5f9` | darker tints |

- Type: system fonts (they cover all 30 scripts). Headings in `ui-rounded` (SF Rounded on Apple), 800 weight. Body 20px, line height 1.6. Never below 16px.
- Shapes: pills for buttons and chips, 22px cards, 32px large panels.
- Tap targets ≥ 60px for header controls and buttons, ≥ 44px for footer links.
- Layout: max 1160px. Desktop: two-column hero, 3-column groups (Memory spans two rows), 3-column features. Tablet (≤960px): 2 columns. Phone (≤720px): one column, board under the copy, full-width store button, language button shows only the globe.
- Right-to-left: Arabic and Hebrew get `dir="rtl"`; CSS uses logical properties.

## Copy rules
- No health or performance claims (`scripts/check-copy.sh`). Say "fun mind exercise".
- Game, group and setting names come from the app (`src/i18n/app.json`), so they match what people see on their phone.
- Keep the app's register per language (formal Sie/vous/usted/u/Ön, informal sen/du/tu/sinä...).
- No invented numbers, reviews or prices. Prices differ per country, so the site names the plans only.
