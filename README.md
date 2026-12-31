# 100 HP

**Website security health check.** Every website starts with 100 HP, and weak
settings take some away. In Japan, "HP" is also short for "homepage".

A simple English/Japanese website security checker by Ajinkya Pawar.

小さな会社のための、わかりやすいウェブサイト セキュリティ健康診断です。

**Live demo:** https://100hp.vercel.app/

Built with Python, HTML, CSS, and JavaScript. Deployed on Vercel.

## What it checks

- HTTPS
- HSTS
- Content Security Policy
- Clickjacking protection
- MIME sniffing protection
- Referrer Policy
- Permissions Policy
- Secure cookie flags
- TLS certificate expiry (days left)
- SPF email record
- DMARC email record

It gives a score out of 100, a grade, the top fixes in order of importance,
and step-by-step fix guides, all in English or Japanese.

## How the score works

- Website and browser settings: 70 points. TLS certificate: 10. SPF and DMARC: 20.
- A setting that is present but weak gets part of its points.
- Something we could not check is left out, so it does not lower the score.
- An invalid certificate limits the score to 39, because browsers block the site.
- Email records are checked on the main domain (`docs.example.com` uses `example.com`).

This is a basic public-settings check. It is not a full VAPT scan.
Only check a website you own or have permission to check.

## Run locally on Windows

1. Open this folder in VS Code.
2. Open Terminal > New Terminal.
3. Run:

```powershell
py app.py
```

4. Open <http://127.0.0.1:8000>.
5. Try `https://example.com`.
6. Click 日本語 to see the Japanese page.
7. Press Ctrl+C in the terminal to stop.

No extra Python packages are needed for this MVP.

## Code layout

- `app.py`: web server, rate limit and short-lived report cache
- `healthcheck/network.py`: safe requests to public websites and DNS
- `healthcheck/checks.py`: the 11 checks (no network, easy to test)
- `healthcheck/report.py`: runs a scan, then works out score, grade and priorities
- `healthcheck/i18n.py`, `healthcheck/guides.py`: English and Japanese text
- `healthcheck/handoff.py`: fix list for a developer and AI-ready report
- `healthcheck/pixels.py`: original pixel art and lettering, drawn as SVG
- `healthcheck/views.py`, `templates/`, `static/`: the web page

## Branches

- `main`: the live site. Vercel deploys every push.
- `develop`: finished work waiting for the next release.
- `feature/...`, `fix/...`: one branch per change, started from `develop`.

Flow: `feature/...` → `develop` (check the Vercel preview) → `main`.

## Run the tests

```powershell
py -m unittest
```

## Roadmap

Free:

- Basic website and email security check
- Score, grade, and simple fix guide
- English and Japanese

Paid later:

- Scan history
- Weekly monitoring and email alerts
- PDF client report
- Multiple websites
- Team accounts

Next technical steps:

- DKIM check
- Shared rate limiting (the current limit is per server instance)
- User accounts and database
- Hosting on a custom domain
