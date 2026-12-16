#!/usr/bin/env python3
"""Builds keepsharp.app as static HTML in 30 languages.

Run from the repo root:  python3 src/build.py
Text comes from src/i18n/site/<lang>.json (site copy) and src/i18n/app.json
(strings copied from the app's Localizable.xcstrings, so game names match the app).
English lives at /, other languages at /<lang>/.
"""
import html
import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SITE = "https://keepsharp.app"
EMAIL = "support@keepsharp.app"
# The live App Store page. apps.apple.com sends each visitor to their own country's store.
APP_ID = "6843934398"
APP_STORE = f"https://apps.apple.com/app/id{APP_ID}"
CSS_VERSION = "8"

# Same order and names as the app's language picker.
LANGS = [
    ("en", "English"), ("zh-Hans", "简体中文"), ("zh-Hant", "繁體中文"), ("es", "Español"),
    ("pt-BR", "Português (Brasil)"), ("ja", "日本語"), ("de", "Deutsch"), ("fr", "Français"),
    ("ru", "Русский"), ("ko", "한국어"), ("it", "Italiano"), ("tr", "Türkçe"), ("ar", "العربية"),
    ("hi", "हिन्दी"), ("id", "Bahasa Indonesia"), ("vi", "Tiếng Việt"), ("th", "ไทย"),
    ("nl", "Nederlands"), ("pl", "Polski"), ("sv", "Svenska"), ("uk", "Українська"),
    ("he", "עברית"), ("ms", "Bahasa Melayu"), ("cs", "Čeština"), ("ro", "Română"),
    ("el", "Ελληνικά"), ("hu", "Magyar"), ("da", "Dansk"), ("fi", "Suomi"), ("nb", "Norsk bokmål"),
]
RTL = {"ar", "he"}
NO_LETTER_GAMES = {"zh-Hans", "zh-Hant", "ja", "ko", "th", "hi", "ar", "he", "vi"}
LETTER_GAMES = {"Mixed-Up Words", "Missing Letter", "Word Search"}
FREE_GAMES = ["Card Match", "Word Recall", "Number Trail", "What's Missing?"]
# The paywall's own renewal terms, so the site says exactly what the app says.
RENEWAL = ("The yearly plan renews automatically at the same price unless you cancel at least 24 hours before "
           "the end of the year. Payment is charged to your Apple Account. You can cancel any time in "
           "Settings > Apple Account > Subscriptions.")
# og:locale wants language_TERRITORY. Same regions as the app's store screenshots.
OG_LOCALES = {
    "en": "en_US", "zh-Hans": "zh_CN", "zh-Hant": "zh_TW", "es": "es_ES", "pt-BR": "pt_BR", "ja": "ja_JP",
    "de": "de_DE", "fr": "fr_FR", "ru": "ru_RU", "ko": "ko_KR", "it": "it_IT", "tr": "tr_TR", "ar": "ar_SA",
    "hi": "hi_IN", "id": "id_ID", "vi": "vi_VN", "th": "th_TH", "nl": "nl_NL", "pl": "pl_PL", "sv": "sv_SE",
    "uk": "uk_UA", "he": "he_IL", "ms": "ms_MY", "cs": "cs_CZ", "ro": "ro_RO", "el": "el_GR", "hu": "hu_HU",
    "da": "da_DK", "fi": "fi_FI", "nb": "nb_NO",
}

# Category key in app.json, accent, games (catalog order, as in GameKind.swift).
CATEGORIES = [
    ("Recall", "yellow", ["Card Match", "Sequence Recall", "Word Recall", "What's Missing?", "Look Back",
                          "Grid Recall", "Pairs to Remember", "Where Was It?"]),
    ("Focus", "coral", ["Spot & Tap", "Number Trail", "Color Words", "Arrows", "Which Has More?",
                        "Rule Switch", "Spot the Difference"]),
    ("Numbers", "sky", ["Make the Total", "Change Counter", "What Comes Next?", "Clock Time", "Balance Scales"]),
    ("Words", "mint", ["Word Groups", "Mixed-Up Words", "Missing Letter", "Word Search", "Sort It Out"]),
    ("Puzzles", "lilac", ["Slide Tiles", "Light Switch", "Turned Shapes", "Tower Move", "Copy the Pattern"]),
]

APP = json.loads((SRC / "i18n" / "app.json").read_text())
# One page per game in every language (games.json holds their text).
GAMES = json.loads((SRC / "i18n" / "games.json").read_text())
GAME_UI = GAMES.pop("_ui")
GAMES.pop("_note")
ALL_LANGS = [c for c, _ in LANGS]
GAME_LANGS = ALL_LANGS
SITE_TEXT = {code: json.loads((SRC / "i18n" / "site" / f"{code}.json").read_text()) for code, _ in LANGS}

e = html.escape


def prefix(lang):
    return "/" if lang == "en" else f"/{lang}/"


def url(lang, page=""):
    return prefix(lang) + (f"{page}/" if page else "")


class T:
    """Text for one language."""

    def __init__(self, lang):
        self.lang = lang
        self.s = SITE_TEXT[lang]

    def app(self, key):
        return APP[key][self.lang]

    def __call__(self, key, **kw):
        text = self.s[key]
        ui = {
            "settings": self.app("Settings"), "textsize": self.app("Text size"),
            "language": self.app("Language"), "restore": self.app("Restore Purchases"),
            "manage": self.app("Manage Subscription"),
        }
        ui["icloud"] = APP["iCloud sync"][self.lang]
        ui.update(kw)
        for k, v in ui.items():
            text = text.replace("{" + k + "}", str(v))
        return text

    def games(self, names):
        return [g for g in names if not (self.lang in NO_LETTER_GAMES and g in LETTER_GAMES)]

    @property
    def game_count(self):
        return sum(len(self.games(g)) for _, _, g in CATEGORIES)


# ---------- small SVG icons (original, simple shapes) ----------
ICONS = {
    "globe": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 3.9 5.5 3.9 9s-1.3 6.5-3.9 9c-2.6-2.5-3.9-5.5-3.9-9S9.4 5.5 12 3z"/></svg>',
    "chev": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
    "today": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="M8 15l2.5 2.5L16 13"/></svg>',
    "text": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 19L9 5l5 14M5.8 14.5h6.4"/><path d="M15 19l3-8 3 8M15.9 16.5h4.2"/></svg>',
    "pace": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4h10M7 20h10M8 4c0 4 8 4 8 8s-8 4-8 8M16 4c0 4-8 4-8 8s8 4 8 8"/></svg>',
    "bell": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 10a6 6 0 1112 0c0 5 2 6 2 6H4s2-1 2-6z"/><path d="M10 19a2 2 0 004 0"/></svg>',
    "widget": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="8" rx="2"/><rect x="3" y="13" width="18" height="8" rx="2"/></svg>',
    "cloud": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 18h10.5a4 4 0 00.6-7.95A6 6 0 006.3 9.2 4.5 4.5 0 007 18z"/></svg>',
    "heart": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 017-2.6A4 4 0 0119 10c0 5.6-7 10-7 10z"/></svg>',
    "access": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="4.5" r="2"/><path d="M4 8.5l8 1.5 8-1.5M12 10v5l-3 6M12 15l3 6"/></svg>',
    "check": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M4 7l8 6 8-6"/></svg>',
    "download": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="2.5" width="12" height="19" rx="3"/><path d="M12 7v7.5M9 11.5l3 3 3-3"/></svg>',
}


def icon(name):
    return f'<span class="ico">{ICONS[name]}</span>'


def store_button(t):
    """Link to KeepSharp on the App Store (text button; no Apple logo, per Apple's badge rules)."""
    return f'<a class="store-btn" href="{APP_STORE}">{icon("download")}<span>{e(t("get"))}</span></a>'


# ---------- page parts ----------
def lang_redirect(langs):
    """On English pages, send visitors to their own language, if this page exists in it."""
    return LANG_REDIRECT_JS % json.dumps(langs)


LANG_REDIRECT_JS = """<script>
(function(){try{
var L=%s,s=localStorage.getItem('ks-lang');
function pick(t){t=(t||'').toLowerCase();if(!t)return null;
if(t.indexOf('zh')==0)return(/hant|tw|hk|mo/.test(t))?'zh-Hant':'zh-Hans';
if(t.indexOf('pt')==0)return'pt-BR';if(/^(nb|no|nn)/.test(t))return'nb';
var p=t.split('-')[0];for(var i=0;i<L.length;i++){if(L[i].toLowerCase()==p)return L[i];}return null;}
var w=s;if(!w){var a=navigator.languages||[navigator.language];for(var j=0;j<a.length&&!w;j++)w=pick(a[j]);}
if(w&&w!='en'&&L.indexOf(w)>-1)location.replace('/'+w+location.pathname+location.hash);
}catch(e){}})();
</script>"""

REMEMBER_LANG = """<script>
document.addEventListener('click',function(ev){var a=ev.target.closest&&ev.target.closest('a[data-lang]');
if(a){try{localStorage.setItem('ks-lang',a.getAttribute('data-lang'))}catch(e){}}});
</script>"""


def structured_data(t, description):
    """schema.org data for the home page, so search engines know this is an iOS game app."""
    home_url = f"{SITE}{url(t.lang, '')}"
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "KeepSharp",
             "inLanguage": [c for c, _ in LANGS]},
            {"@type": "MobileApplication", "@id": f"{home_url}#app", "name": "KeepSharp", "url": home_url,
             "description": description, "operatingSystem": "iOS, iPadOS",
             "applicationCategory": "GameApplication", "applicationSubCategory": "Puzzle",
             "inLanguage": t.lang, "image": f"{SITE}/assets/icon-512.png",
             "installUrl": APP_STORE, "downloadUrl": APP_STORE, "sameAs": APP_STORE,
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}},
        ],
    }
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'\n<script type="application/ld+json">{text}</script>'


def head(t, page, title, description, noindex=False, extra="", langs=ALL_LANGS, redirect=True):
    """langs: the languages this page exists in (hreflang alternates and the English redirect)."""
    alts = "\n".join(
        f'<link rel="alternate" hreflang="{c}" href="{SITE}{url(c, page)}">' for c in langs
    ) + f'\n<link rel="alternate" hreflang="x-default" href="{SITE}{url("en", page)}">'
    redirect = lang_redirect(langs) if t.lang == "en" and redirect else ""
    robots = '\n<meta name="robots" content="noindex">' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="{t.lang}" dir="{'rtl' if t.lang in RTL else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{SITE}{url(t.lang, page)}">{robots}
{alts}
{redirect}
<meta name="theme-color" content="#fff8ec" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b1b33" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="KeepSharp">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{SITE}{url(t.lang, page)}">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{OG_LOCALES[t.lang]}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/site.css?v={CSS_VERSION}">{extra}
</head>"""


def lang_menu(t, page, langs=ALL_LANGS):
    current = dict(LANGS)[t.lang]
    items = "".join(
        f'<li><a href="{url(c, page if c in langs else "")}" hreflang="{c}" lang="{c}" data-lang="{c}"'
        f'{" aria-current=\"true\"" if c == t.lang else ""}>{e(n)}</a></li>'
        for c, n in LANGS
    )
    return f"""<details class="lang">
  <summary aria-label="{e(t.app('Language'))}: {e(current)}">{icon('globe')}<span class="lang-name">{e(current)}</span>{icon('chev')}</summary>
  <ul class="lang-list">{items}</ul>
</details>"""


def header(t, page, langs=ALL_LANGS):
    games_link = f'<a href="{url(t.lang)}#games">{e(t.app("Games"))}</a>'
    return f"""<a class="skip" href="#main">{e(t('skip'))}</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{url(t.lang)}" aria-label="KeepSharp, {e(t('home'))}">
      <img src="/assets/icon-192.png" alt="" width="44" height="44"><span>KeepSharp</span>
    </a>
    <nav class="nav" aria-label="KeepSharp">
      {games_link}
      <a href="{url(t.lang, 'support')}"{' aria-current="page"' if page == 'support' else ''}>{e(t('support'))}</a>
    </nav>
    {lang_menu(t, page, langs)}
  </div>
</header>"""


def footer(t, page, langs=ALL_LANGS):
    links = "".join(
        f'<li><a href="{url(c, page if c in langs else "")}" hreflang="{c}" lang="{c}" data-lang="{c}">{e(n)}</a></li>'
        for c, n in LANGS
    )
    return f"""<footer class="foot">
  <div class="wrap">
    <div class="foot-top">
      <div class="foot-brand">
        <a class="brand" href="{url(t.lang)}"><img src="/assets/icon-192.png" alt="" width="40" height="40"><span>KeepSharp</span></a>
        <p>{e(t.app('A few minutes of fun mind exercise, every day.'))}</p>
      </div>
      <ul class="foot-links">
        <li><a href="{url(t.lang, 'support')}">{e(t('support'))}</a></li>
        <li><a href="{url(t.lang, 'privacy')}">{e(t.app('Privacy Policy'))}</a></li>
        <li><a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">{e(t.app('Terms of Use'))}</a></li>
        <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
      </ul>
    </div>
    <nav class="foot-langs" aria-label="{e(t.app('Language'))}">
      <h2>{e(t.app('Language'))}</h2>
      <ul>{links}</ul>
    </nav>
    <p class="copy">© 2026 KeepSharp</p>
  </div>
</footer>
{REMEMBER_LANG}
</body>
</html>
"""


def board(t):
    """The hero picture: a game board drawn in CSS, echoing the app icon."""
    tiles = ["n", "n", "y", "n", "star", "n", "c", "n", "n"]
    cells = "".join(
        f'<span class="tile t-{k}">'
        + ('<svg viewBox="0 0 24 24"><path d="M12 2.8l2.7 5.9 6.4.7-4.8 4.4 1.3 6.3L12 17l-5.6 3.1 1.3-6.3-4.8-4.4 6.4-.7z"/></svg>' if k == "star" else "")
        + "</span>"
        for k in tiles
    )
    return f'<div class="board" aria-hidden="true">{cells}</div>'


def shots_lang(t):
    for lang in (t.lang, "en"):
        if (ROOT / "assets" / "screens" / lang / "home.webp").exists():
            return lang
    return None


def gallery(t):
    lang = shots_lang(t)
    if not lang:
        return ""
    items = [("cardmatch", "Card Match"), ("progress", "Your Progress"), ("wordrecall", "Word Recall")]
    figs = "".join(
        f'<figure><div class="phone"><img src="/assets/screens/{lang}/{f}.webp" width="660" height="1434" '
        f'alt="{e(t.app(k))}" loading="lazy"></div><figcaption>{e(t.app(k))}</figcaption></figure>'
        for f, k in items
    )
    return f'<div class="gallery">{figs}</div>'


def hero_visual(t):
    shots = ROOT / "assets" / "screens"
    for lang in (t.lang, "en"):
        f = shots / lang / "home.webp"
        if f.exists():
            return (f'<figure class="phone"><img src="/assets/screens/{lang}/home.webp" width="660" height="1434" '
                    f'alt="{e(t.app("Today"))}" loading="eager" fetchpriority="high"></figure>{board(t)}')
    return board(t)


def home(t):
    n = t.game_count
    cats = []
    free_tag = f' <span class="free">{e(t("free"))}</span>'
    for key, color, games in CATEGORIES:
        games = t.games(games)
        chips = "".join(
            f'<li>{game_link(t, g)}{free_tag if g in FREE_GAMES else ""}</li>'
            for g in games
        )
        cats.append(f"""<article class="cat cat-{color}">
  <h3>{e(t.app(key))} <span class="count">{len(games)}</span></h3>
  <ul>{chips}</ul>
</article>""")
    features = [
        ("today", t("three_title"), t.app("Today's three games are ready when you are.")),
        ("text", t.app("Text size"), t.app("Make the text in KeepSharp bigger without changing the rest of your iPhone.")),
        ("pace", t.app("Take as long as you like.").rstrip(".。"),
         t.app("Timed mode") + (" : " if t.lang == "fr" else ("：" if t.lang in ("ja", "zh-Hans", "zh-Hant") else ": "))
         + t.app("Off by default. Turn it on if you'd like a clock while you play.")),
        ("bell", t.app("Daily reminder"), t.app("Off by default. One short note a day, and none on days you have already played.")),
        ("widget", t("widget_title"), t.app("Your days in a row and today's games.")),
        ("cloud", t.app("iCloud sync"), t.app("Off by default. Turn it on to see the same results and streak on all your devices with the same Apple Account.")),
    ]
    feats = "".join(
        f'<li class="feat">{icon(i)}<h3>{e(h)}</h3><p>{e(b)}</p></li>' for i, h, b in features
    )
    free = "".join(f"<li>{icon('check')}{e(t.app(g))}</li>" for g in FREE_GAMES)
    # seo_title (optional, per language) names what the app is, for search results.
    title = t.s.get("seo_title") or f"KeepSharp: {t.app('A few minutes of fun mind exercise, every day.')}"
    return f"""{head(t, '', title, t('hero_sub', n=n), extra=structured_data(t, t('hero_sub', n=n)))}
<body>
{header(t, '')}
<main id="main">
  <section class="hero">
    <div class="wrap hero-in">
      <div class="hero-copy">
        <p class="eyebrow">{e(t('eyebrow'))}</p>
        <h1>{e(t.app('A few minutes of fun mind exercise, every day.'))}</h1>
        <p class="lead">{e(t('hero_sub', n=n))}</p>
        <div class="cta-row">
          {store_button(t)}
        </div>
        <ul class="trust">
          <li>{icon('check')}{e(t.app('No ads and no account, ever'))}</li>
          <li>{icon('check')}{e(t('langs30'))}</li>
        </ul>
      </div>
      <div class="hero-art">{hero_visual(t)}</div>
    </div>
  </section>

  <section class="games" id="games" aria-labelledby="games-h">
    <div class="wrap">
      <div class="sec-head">
        <h2 id="games-h">{e(t('games_title', n=n))}</h2>
        <p>{e(t('games_sub'))}</p>
      </div>
      <div class="cats">{''.join(cats)}</div>
    </div>
  </section>

  <section class="features" aria-labelledby="feat-h">
    <div class="wrap">
      <div class="sec-head"><h2 id="feat-h">{e(t('feat_title'))}</h2></div>
      {gallery(t)}
      <ul class="feat-grid">{feats}</ul>
    </div>
  </section>

  <section class="family" aria-labelledby="fam-h">
    <div class="wrap family-in">
      <div class="fam-card">
        {icon('heart')}
        <h2 id="fam-h">{e(t('family_title'))}</h2>
        <p>{e(t('family_body'))}</p>
      </div>
      <div class="fam-card">
        {icon('access')}
        <h2>{e(t('a11y_title'))}</h2>
        <p>{e(t('a11y_body'))}</p>
      </div>
    </div>
  </section>

  <section class="pricing" aria-labelledby="price-h">
    <div class="wrap price-in">
      <div>
        <h2 id="price-h">{e(t('price_title'))}</h2>
        <p>{e(t('price_free'))}</p>
        <ul class="free-list">{free}</ul>
      </div>
      <div class="full-card">
        <h3>{e(t.app('KeepSharp Full'))}</h3>
        <p>{e(t('price_full'))}</p>
        <ul class="plain">
          <li>{icon('check')}{e(t.app('Pay one time. Yours to keep.'))}</li>
          <li>{icon('check')}{e(t.app('Renews each year. Cancel any time.'))}</li>
        </ul>
        <p class="fine">{e(t.app(RENEWAL))}</p>
      </div>
    </div>
  </section>
</main>
{footer(t, '')}"""


def privacy(t):
    sections = [
        (t.app("What stays on your device"), e(t("priv_device"))),
        (t.app("Daily reminder"), e(t("priv_reminder"))),
        (t.app("No account, no ads, no tracking"), e(t.app("KeepSharp has no sign-in, shows no ads and contains no analytics or tracking tools."))),
        (t.app("Purchases"), e(t.app("Purchases are handled by Apple. We never see your payment details. Apple's privacy policy applies to the App Store."))
         + ' <a href="https://www.apple.com/legal/privacy/">apple.com/legal/privacy</a>'),
        (t.app("Children"), e(t.app("KeepSharp collects no data from anyone, including children."))),
        (t.app("Changes"), e(t("priv_changes"))),
        (t("contact"), f'{e(t("priv_contact"))} <a href="mailto:{EMAIL}">{EMAIL}</a>'),
    ]
    body = "".join(f"<h2>{e(h)}</h2><p>{p}</p>" for h, p in sections)
    title = f"{t.app('Privacy Policy')} · KeepSharp"
    return f"""{head(t, 'privacy', title, t.app('KeepSharp does not collect personal data.'))}
<body>
{header(t, 'privacy')}
<main id="main" class="doc">
  <div class="wrap narrow">
    <p class="eyebrow">KeepSharp</p>
    <h1>{e(t.app('Privacy Policy'))}</h1>
    <p class="callout">{icon('check')}<strong>{e(t.app('KeepSharp does not collect personal data.'))}</strong></p>
    {body}
    <p class="updated">{e(t.app('Last updated: December 2026'))}</p>
  </div>
</main>
{footer(t, 'privacy')}"""


def support(t):
    faq = [
        ("q_text", "a_text"), ("q_lang", "a_lang"), ("q_restore", "a_restore"),
        ("q_cancel", "a_cancel"), ("q_sync", "a_sync"), ("q_data", "a_data"),
    ]
    items = ""
    for q, a in faq:
        extra = f' <a href="{url(t.lang, "privacy")}">{e(t.app("Privacy Policy"))}</a>' if q == "q_data" else ""
        if q == "q_cancel":
            extra = f"</p><p>{e(t.app(RENEWAL))}"
        items += f'<details class="qa"><summary>{e(t(q))}{icon("chev")}</summary><p>{e(t(a))}{extra}</p></details>'
    title = f"{t('support_title')} · KeepSharp"
    return f"""{head(t, 'support', title, t('support_intro'))}
<body>
{header(t, 'support')}
<main id="main" class="doc">
  <div class="wrap narrow">
    <h1>{e(t('support_title'))}</h1>
    <p class="lead">{e(t('support_intro'))}</p>
    <a class="mail-card" href="mailto:{EMAIL}">{icon('mail')}<span><small>{e(t('email'))}</small>{EMAIL}</span></a>
    <div class="faq">{items}</div>
  </div>
</main>
{footer(t, 'support')}"""


def not_found(t):
    return f"""{head(t, '', 'KeepSharp', t('nf_title'), noindex=True, redirect=False)}
<body>
{header(t, '')}
<main id="main" class="doc">
  <div class="wrap narrow nf">
    {board(t)}
    <h1>{e(t('nf_title'))}</h1>
    <p><a class="btn" href="/">{e(t('nf_home'))}</a></p>
  </div>
</main>
{footer(t, '')}"""


def game_page_path(name):
    return f"games/{GAMES[name]['slug']}"


def game_link(t, name):
    """A game's name on the home page: a link where the game has its own page in this language."""
    if t.lang in GAME_LANGS:
        return f'<a href="{url(t.lang, game_page_path(name))}">{e(t.app(name))}</a>'
    return e(t.app(name))


def game_category(name):
    for key, color, games in CATEGORIES:
        if name in games:
            return key, color, games
    raise KeyError(name)


def webp_size(head):
    """Width and height of a lossy (VP8) WebP from its first bytes."""
    assert head[12:16] == b"VP8 ", "expected a lossy WebP"
    return int.from_bytes(head[26:28], "little") & 0x3FFF, int.from_bytes(head[28:30], "little") & 0x3FFF


def game_page(t, name):
    g = GAMES[name][t.lang]
    ui = GAME_UI[t.lang]
    cat, color, siblings = game_category(name)
    n = t.game_count
    page = game_page_path(name)
    title_name = t.app(name)
    summary = g["summary"]

    def fill(text, **kw):
        values = {"name": title_name, "cat": t.app(cat), "n": n, "summary": summary.rstrip(".。।"),
                  "timed": t.app("Timed mode"), "settings": t.app("Settings"),
                  "free": ", ".join(t.app(f) for f in FREE_GAMES)}
        values.update(kw)
        for k, v in values.items():
            text = text.replace("{" + k + "}", str(v))
        return text

    # "What's Missing?: Find…" reads badly; a name that ends in a question mark needs no colon.
    title = fill(ui["title"]).replace("?: ", "? ").replace("？: ", "？").replace("؟: ", "؟ ")
    description = fill(ui["meta"], summary=summary, how=g["how"][0])
    page_url = f"{SITE}{url(t.lang, page)}"
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "@id": page_url, "url": page_url, "name": title, "description": description,
             "inLanguage": t.lang, "isPartOf": {"@id": f"{SITE}/#website"},
             "about": {"@type": "Game", "name": title_name, "description": summary},
             **({"primaryImageOfPage": f"{SITE}/assets/games/{GAMES[name]['slug']}.webp"}
                if (ROOT / "assets" / "games" / f"{GAMES[name]['slug']}.webp").exists() else {}),
             "breadcrumb": {"@id": f"{page_url}#crumbs"}},
            {"@type": "BreadcrumbList", "@id": f"{page_url}#crumbs", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "KeepSharp", "item": f"{SITE}{url(t.lang)}"},
                {"@type": "ListItem", "position": 2, "name": ui["crumb_games"], "item": f"{SITE}{url(t.lang)}#games"},
                {"@type": "ListItem", "position": 3, "name": title_name, "item": page_url},
            ]},
        ],
    }
    ld = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    steps = "".join(f"<li>{e(step)}</li>" for step in g["how"])
    price = fill(ui["price_free"] if name in FREE_GAMES else ui["price_full"]).replace("?.", "?").replace("?。", "?").replace("？。", "？").replace("؟.", "؟")
    # One English screenshot per game, used in every language.
    shot_file = ROOT / "assets" / "games" / f"{GAMES[name]['slug']}.webp"
    shot = ""
    if shot_file.exists():
        with open(shot_file, "rb") as fh:
            sw, sh = webp_size(fh.read(64))
        shot = (f'<figure class="game-shot"><div class="phone"><img src="/assets/games/{shot_file.name}" '
                f'width="{sw}" height="{sh}" alt="{e(title_name)}: {e(summary)}"></div></figure>')
    more = "".join(
        f'<li><a href="{url(t.lang, game_page_path(o))}">{e(t.app(o))}</a></li>'
        for o in t.games(siblings) if o != name
    )
    return f"""{head(t, page, title, description, extra=f'\n<script type="application/ld+json">{ld}</script>', langs=GAME_LANGS)}
<body>
{header(t, page, GAME_LANGS)}
<main id="main" class="doc game">
  <div class="wrap narrow">
    <nav class="crumbs" aria-label="{e(ui['crumb_games'])}">
      <a href="{url(t.lang)}">KeepSharp</a><span aria-hidden="true">›</span><a href="{url(t.lang)}#games">{e(ui['crumb_games'])}</a><span aria-hidden="true">›</span><span aria-current="page">{e(title_name)}</span>
    </nav>
    <header class="game-head cat-{color}">
      <p class="eyebrow">{e(fill(ui['eyebrow']))}</p>
      <h1>{e(title_name)}</h1>
      <p class="lead">{e(summary)}</p>
    </header>
    {shot}
    <h2>{e(ui['how_title'])}</h2>
    <ol class="steps">{steps}</ol>
    <h2>{e(ui['tip_title'])}</h2>
    <p class="callout">{icon('check')}<span>{e(g['tip'])}</span></p>
    <h2>{e(ui['levels_title'])}</h2>
    <p>{e(ui['levels_body'])}</p>
    <p>{e(fill(ui['pace_body']))}</p>
    <h2>{e(ui['price_title'])}</h2>
    <p>{e(price)}</p>
    <p class="store-row">{store_button(t)}</p>
    <section class="more cat cat-{color}" aria-labelledby="more-h">
      <h2 id="more-h">{e(fill(ui['more_title']))}</h2>
      <ul>{more}</ul>
      <p><a href="{url(t.lang)}#games">{e(fill(ui['all_games']))}</a></p>
    </section>
  </div>
</main>
{footer(t, page, GAME_LANGS)}"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def main():
    for code, _ in LANGS:
        t = T(code)
        base = ROOT if code == "en" else ROOT / code
        if code != "en" and base.exists():
            shutil.rmtree(base)
        write(base / "index.html", home(t))
        write(base / "privacy" / "index.html", privacy(t))
        write(base / "support" / "index.html", support(t))
        if code in GAME_LANGS:
            if (base / "games").exists():
                shutil.rmtree(base / "games")
            for name in t.games(GAMES):
                write(base / game_page_path(name) / "index.html", game_page(t, name))
    write(ROOT / "404.html", not_found(T("en")))
    pages = [(p, ALL_LANGS, "") for p in ("", "support", "privacy")]
    for name in GAMES:
        shot = ROOT / "assets" / "games" / f"{GAMES[name]['slug']}.webp"
        image = f"<image:image><image:loc>{SITE}/assets/games/{shot.name}</image:loc></image:image>" if shot.exists() else ""
        pages.append((game_page_path(name), [c for c in GAME_LANGS if name in T(c).games([name])], image))
    urls = []
    for page, langs, image in pages:
        alts = "".join(
            f'<xhtml:link rel="alternate" hreflang="{c}" href="{SITE}{url(c, page)}"/>' for c in langs
        ) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{url("en", page)}"/>'
        for code in langs:
            urls.append(f"<url><loc>{SITE}{url(code, page)}</loc>{alts}{image}</url>")
    write(ROOT / "sitemap.xml",
          '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(urls) + "\n</urlset>\n")
    write(ROOT / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(f"Built {len(LANGS)} languages × 3 pages, {len(GAMES)} game pages in {len(GAME_LANGS)} languages, "
          f"{len(urls)} URLs in the sitemap")


if __name__ == "__main__":
    main()
