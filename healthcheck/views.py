"""Turn reports into HTML. Everything dynamic goes through esc()."""

import hashlib
import re
import urllib.parse
from html import escape as esc
from pathlib import Path

from .checks import CHECKS, FAIL, GROUPS, PASS, UNKNOWN, WARN
from .guides import guide
from .handoff import ai_prompt, developer_text
from .i18n import LANGUAGES, check_text, detail, text
from .pixels import cloud, heart, hero, lettering, theme_icons

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_FILES = {
    "styles.css": "text/css; charset=utf-8",
    "app.js": "text/javascript; charset=utf-8",
    "theme.js": "text/javascript; charset=utf-8",
    "favicon.svg": "image/svg+xml",
    "ground.svg": "image/svg+xml",
}
MOODS = {"low": "good", "medium": "mid", "high": "bad"}
THREAT_STARS = {"low": 1, "medium": 3, "high": 5}
ICONS = {PASS: "✓", WARN: "!", FAIL: "✕", UNKNOWN: "?"}
BADGE_ICONS = {"https": "🛡️", "headers": "🧱", "cookies": "🍪", "tls": "⏳", "email": "✉️"}
EXAMPLE = "example.com"
PLATFORMS = ("WordPress", "Cloudflare", "Nginx", "Apache")
STANDARDS = "OWASP Top 10:2025 A02 · ISO/IEC 27001:2022 A.8.9, A.8.26"

TEMPLATE = (BASE_DIR / "templates" / "index.html").read_text(encoding="utf-8")
STATIC = {name: (BASE_DIR / "static" / name).read_bytes() for name in STATIC_FILES}
ASSET_VERSION = hashlib.sha256(b"".join(STATIC.values())).hexdigest()[:10]


def fill(template, values):
    """Replace each {{NAME}} once, so inserted values are never re-expanded."""
    return re.sub(r"\{\{(\w+)\}\}", lambda match: values[match.group(1)], template)


def bar_html(percent, bar_id, blocks):
    """A framed game bar made of blocks."""
    step = 100 / blocks
    shapes = "".join(
        f'<rect x="{i * step:g}" width="{step - .8:g}" height="100%"/>' for i in range(blocks)
    )
    return f"""<svg class="bar {bar_id}" viewBox="0 0 99.2 8" preserveAspectRatio="none" aria-hidden="true">
    <clipPath id="{bar_id}">{shapes}</clipPath>
    <g clip-path="url(#{bar_id})">
      <rect class="bar-track" width="100" height="8"/>
      <rect class="bar-value" width="{percent}" height="8"/>
    </g>
  </svg>"""


def hp_html(report, lang):
    return f"""<div class="hp {MOODS[report.risk]}" role="img" aria-label="{esc(text('hp_label', lang, score=report.score))}">
  <p class="hp-number" data-score="{report.score}">{heart()}<b>{lettering(str(report.score))}</b><i>{lettering('/100 HP')}</i></p>
  {bar_html(report.score, "hp-bar", 20)}
</div>"""


def stats_html(report, lang):
    rows = ""
    for group in GROUPS:
        percent = report.group_score(group)
        if percent is None:
            value = f'<dd>{esc(text("status_unknown", lang))}</dd>'
        else:
            value = f'<dd>{bar_html(percent, f"bar-{group}", 10)}<span>{percent}%</span></dd>'
        rows += f'<div><dt>{esc(text(f"group_{group}", lang))}</dt>{value}</div>'
    return f'<dl class="stats" aria-label="{esc(text("stats", lang))}">{rows}</dl>'


def counts_html(report, lang):
    counts = [
        ("pass", report.count(PASS), "count_passed"),
        ("fail", report.count(WARN, FAIL), "count_issues"),
        ("unknown", report.count(UNKNOWN), "count_unknown"),
    ]
    return "".join(
        f'<li class="chip {css}"><b>{number}</b> {esc(text(key, lang))}</li>'
        for css, number, key in counts if number
    )


def summary_html(report, lang):
    verdict = "bad_cert" if report.bad_certificate else report.grade
    stars = THREAT_STARS[report.risk]
    start = (f'<a class="block-button start" href="#quests">{esc(text("go_to_quests", lang))}</a>'
             if report.issues else "")
    badges = "".join(
        f'<li>{BADGE_ICONS[name]} {esc(text(f"badge_{name}", lang))}</li>' for name in report.badges
    )
    badges_html = (
        f'<div class="badges"><span>{esc(text("badges", lang))}</span><ul>{badges}</ul></div>'
        if badges else ""
    )
    return f"""<section class="summary card">
  <div class="player">{hero(MOODS[report.risk])}</div>
  <div class="summary-text">
    {hp_html(report, lang)}
    <p class="grade">{esc(text('grade', lang))} <b>{report.grade.upper()}</b>
      <span>{esc(text('rank', lang))}: {esc(text(f'rank_{report.grade}', lang))}</span></p>
    <h2>{esc(text(f'verdict_{verdict}', lang))}</h2>
    <p class="threat {report.risk}">{esc(text('threat', lang))}
      <span class="stars" aria-hidden="true">{"★" * stars}<i>{"★" * (5 - stars)}</i></span>
      <b>{esc(text(f'risk_{report.risk}', lang))}</b></p>
    <ul class="chips">{counts_html(report, lang)}</ul>
    {stats_html(report, lang)}
    {badges_html}
    {start}
  </div>
</section>"""


def after_html(report, lang):
    if not report.issues:
        month = "month_none"
    elif report.get("dmarc").status == WARN:
        month = "month_email"
    else:
        month = "month_general"
    return f"""<section class="after card">
  <h2>{esc(text('after_quests', lang))}</h2>
  <p>{esc(text(month, lang))}</p>
  <div class="actions">
    <button type="button" class="ghost" data-copy-link data-copied="{esc(text('copied', lang))}">{esc(text('copy_link', lang))}</button>
    <button type="button" class="ghost" data-print>{esc(text('print', lang))}</button>
  </div>
  <p class="standards">{esc(text('standards', lang))}: {esc(STANDARDS)}</p>
</section>"""


def guide_html(result, lang, domain):
    rows = ""
    for platform, content, is_code in guide(result.id, lang, domain):
        if is_code:
            copy = esc(text("copy_code", lang))
            body = (f'<div class="code"><pre><code>{esc(content)}</code></pre>'
                    f'<button type="button" class="copy" data-copy-code '
                    f'data-copied="{esc(text("copied", lang))}">{copy}</button></div>')
        else:
            body = f"<p>{esc(content)}</p>"
        only_for = f' data-platform="{platform}"' if platform in PLATFORMS else ""
        rows += f"<div{only_for}><dt>{esc(platform)}</dt><dd>{body}</dd></div>"
    fix = check_text(result.id, lang)[2]
    return (f'<details><summary>{esc(text("fix_guide", lang))}</summary><p class="fix">{esc(fix)}</p>'
            f'<p class="hint">{esc(text("test_first", lang))}</p><dl>{rows}</dl></details>')


def check_html(result, lang, domain):
    name, why, _ = check_text(result.id, lang)
    status = f'<span class="status">{esc(text(f"status_{result.status}", lang))}</span>'
    extra = reward = ""
    if result.status in (WARN, FAIL):
        reward = f'<span class="reward">{esc(text("points", lang, points=result.lost))}</span>'
        extra = (f'<p class="who">{esc(text("who", lang))}: {esc(text(result.check.owner, lang))}</p>'
                 + guide_html(result, lang, domain))
    return f"""<li class="check {result.status}" id="check-{result.id}">
  <span class="icon" aria-hidden="true"><b>{ICONS[result.status]}</b></span>
  <div class="check-body">
    <h3>{esc(name)}</h3>
    <p class="detail">{esc(detail(result, lang))}</p>
    <p class="why">{esc(why)}</p>
    {extra}
  </div>
  <div class="check-side">{reward}{status}</div>
</li>"""


def again_html(url, lang):
    query = urllib.parse.urlencode({"lang": lang, "url": url, "fresh": 1})
    return f'<a class="ghost" href="/?{esc(query)}" data-check-again>{esc(text("check_again", lang))}</a>'


def checks_html(report, lang, url):
    """Problems first and open; everything else folded away."""
    domain = report.domain or "example.com"

    def items(results):
        return "".join(check_html(r, lang, domain) for r in results)

    parts = ""
    if report.issues:
        options = "".join(f"<option>{name}</option>" for name in PLATFORMS)
        parts += f"""<section class="to-fix" id="quests">
  <div class="section-head">
    <div><h2>{lettering(text('quests', lang))}</h2>
      <p>{esc(text('quests_intro', lang))}</p></div>
    <label class="platform" data-needs-js hidden>{esc(text('platform', lang))}
      <select data-platform-picker><option value="">{esc(text('platform_all', lang))}</option>{options}</select>
    </label>
  </div>
  <ul class="checks card">{items(report.issues)}</ul>
  <div class="again">{again_html(url, lang)}</div>
</section>
<section class="help card" data-needs-js hidden>
  {hero("good")}
  <div>
    <h2>{esc(text('help_title', lang))}</h2>
    <p>{esc(text('help_text', lang))}</p>
    <div class="help-buttons">
      <button type="button" class="block-button" data-copy-from="ai-text" data-copied="{esc(text('copied_ai', lang))}">{esc(text('copy_ai', lang))}</button>
      <button type="button" class="ghost" data-copy-from="developer-text" data-copied="{esc(text('copied', lang))}">{esc(text('copy_fixes', lang))}</button>
    </div>
    <pre id="ai-text" data-unknown-platform="{esc(text('ai_platform_unknown', lang))}" hidden>{esc(ai_prompt(report, lang))}</pre>
    <pre id="developer-text" hidden>{esc(developer_text(report, lang))}</pre>
  </div>
</section>"""
    else:
        parts += f'<p class="all-done">{esc(text("quests_done", lang))}</p>'
    for status, key in ((UNKNOWN, "unknown_checks"), (PASS, "passed_checks")):
        results = [r for r in report.results if r.status == status]
        if results:
            is_open = "" if report.issues else " open"
            parts += (f'<details class="folded card"{is_open}>'
                      f'<summary>{esc(text(key, lang, count=len(results)))}</summary>'
                      f'<ul class="checks">{items(results)}</ul></details>')
    return parts


def report_html(report, lang, url):
    checked = report.checked_at.strftime("%Y-%m-%d %H:%M UTC")
    return f"""<div class="wrap report" id="result">
<header class="report-head">
  <div>
    <h1 tabindex="-1">{esc(text('result_for', lang))} <span>{esc(urllib.parse.urlsplit(report.url).hostname or '')}</span></h1>
    <p>{esc(report.url)} · {esc(text('checked_at', lang))} {checked}</p>
  </div>
</header>
{summary_html(report, lang)}
{checks_html(report, lang, url)}
{after_html(report, lang)}
</div>"""


def intro_html(lang):
    return (f'<div class="intro"><h1>{lettering(text("headline", lang))}</h1>'
            f'<p>{esc(text("subtitle", lang))}</p></div>')


def overview_html(lang):
    groups = ""
    for group in GROUPS:
        items = "".join(
            f"<li><b>{esc(check_text(c.id, lang)[0])}</b><span>{esc(check_text(c.id, lang)[1])}</span></li>"
            for c in CHECKS.values() if c.group == group
        )
        groups += f'<section class="card"><h3>{esc(text(f"group_{group}", lang))}</h3><ul>{items}</ul></section>'
    return (f'<div class="scene wrap">{cloud()}{cloud()}{hero("good")}</div>'
            f'<div class="under"><div class="wrap"><h2>{lettering(text("what_we_check", lang))}</h2>'
            f'<div class="overview-grid">{groups}</div></div></div>')


def render_page(lang, url="", report=None, error=""):
    def language_link(code, label):
        query = urllib.parse.urlencode({"lang": code, **({"url": url} if url else {})})
        current = ' aria-current="true"' if code == lang else ""
        return f'<a href="/?{esc(query)}" lang="{code}" hreflang="{code}"{current}>{label}</a>'

    name = text("site_name", lang)
    host = urllib.parse.urlsplit(report.url).hostname if report else ""
    return fill(TEMPLATE, {
        "LANG": lang,
        "PAGE_TITLE": esc(f"{host} - {name}" if host else f"{name} - {text('title', lang)}"),
        "SITE_NAME": esc(name),
        "LOGO": heart() + lettering(name),
        "HERO": hero("good"),
        "THEME_SWITCH": esc(text("theme_switch", lang)),
        "THEME_ICONS": theme_icons(),
        "TITLE": esc(text("title", lang)),
        "META_DESCRIPTION": esc(text("meta_description", lang)),
        "ROBOTS": '<meta name="robots" content="noindex">' if url else "",
        "ASSET_VERSION": ASSET_VERSION,
        "LANGUAGE": esc(text("language", lang)),
        "LANGUAGE_LINKS": "".join(
            language_link(code, label) for code, label in zip(LANGUAGES, ("English", "日本語"))
        ),
        "BODY_CLASS": "has-report" if report else "landing",
        "INTRO": "" if report else intro_html(lang),
        "URL": esc(url),
        "URL_LABEL": esc(text("url_label", lang)),
        "BUTTON": esc(text("button", lang)),
        "CHECKING": esc(text("checking", lang)),
        "SCAN_STEPS": esc(text("scan_steps", lang)),
        "ERROR": f'<p class="error" id="error" role="alert">{esc(error)}</p>' if error else "",
        "ERROR_ATTRS": 'aria-invalid="true" aria-describedby="error"' if error else "",
        "NOTE": esc(text("note", lang)),
        "EXAMPLE": "" if report else
            f'<button type="button" class="example" data-example="{EXAMPLE}">{esc(text("try_example", lang))}</button>',
        "CONTENT": report_html(report, lang, url) if report else overview_html(lang),
        "FOOTER": esc(text("footer", lang)),
    })
