"""Plain-text versions of a report, to paste into an email or an AI chat.

Only our own findings go in here, never text taken from the scanned website, so a
website cannot slip instructions into a visitor's AI chat.
"""

from urllib.parse import urlsplit

from .checks import PASS, UNKNOWN
from .i18n import check_text, detail, text

PLATFORM_SLOT = "{platform}"  # the page fills in the visitor's choice
AI_RULES = ("ai_rule_steps", "ai_rule_order", "ai_rule_ask", "ai_rule_backup",
            "ai_rule_careful", "ai_rule_secrets", "ai_rule_verify")


def developer_text(report, lang):
    """A short fix list. The page adds the report link at the end."""
    lines = [
        text("handoff_title", lang, host=urlsplit(report.url).hostname),
        text("handoff_score", lang, score=report.score),
    ]
    for number, result in enumerate(report.issues, 1):
        name, _, fix = check_text(result.id, lang)
        lines += ["", f"{number}. {name} ({text(result.check.owner, lang)})",
                  f"   {detail(result, lang)}", f"   {fix}"]
    return "\n".join([*lines, "", text("handoff_report", lang)])


def ai_prompt(report, lang):
    """A structured request for any AI chat. The page adds the report link."""
    def label(key, value):
        return f"- {text(key, lang)}: {value}"

    lines = [
        text("ai_request", lang), "",
        f"## {text('ai_rules', lang)}",
        *(f"- {text(rule, lang)}" for rule in AI_RULES), "",
        f"## {text('ai_site', lang)}",
        label("url_label", urlsplit(report.url).hostname),
        label("ai_platform", PLATFORM_SLOT),
        label("ai_score", f"{report.score}/100"),
        label("checked_at", f"{report.checked_at:%Y-%m-%d}"), "",
        f"## {text('ai_problems', lang)}",
    ]
    for number, result in enumerate(report.issues, 1):
        name, why, fix = check_text(result.id, lang)
        lines += [
            f"### {number}. {name}",
            label("ai_status", f"{text(f'status_{result.status}', lang)} (-{result.lost})"),
            label("ai_found", detail(result, lang)),
            label("ai_why", why),
            label("ai_goal", fix), "",
        ]
    for status, title in ((PASS, "ai_good"), (UNKNOWN, "ai_unknown")):
        names = [check_text(r.id, lang)[0] for r in report.results if r.status == status]
        if names:
            lines += [f"## {text(title, lang)}", *(f"- {name}" for name in names), ""]
    return "\n".join([*lines, text("handoff_report", lang)])
