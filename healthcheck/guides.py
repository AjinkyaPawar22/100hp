"""Platform fix guides. {domain} is replaced with the visitor's domain."""

from .i18n import pick


def code(platform, snippet):
    return platform, (snippet, snippet), True


def steps(platform, en, ja):
    return platform, (en, ja), False


OTHER = ("Other email service", "その他のメール")


def header_guide(name, value):
    """Guides for a check that is fixed by adding one response header."""
    return [
        steps("Cloudflare",
              f"Rules > Transform Rules > Modify Response Header: set {name} to {value}",
              f"Rules > Transform Rules > Modify Response Header で、{name} に {value} を設定します。"),
        steps("WordPress",
              f"Use a security headers plugin and set {name} to {value}",
              f"セキュリティヘッダー用プラグインで、{name} に {value} を設定します。"),
        code("Nginx", f'add_header {name} "{value}" always;'),
        code("Apache", f'Header always set {name} "{value}"'),
    ]


CSP = ("default-src 'self'; img-src 'self' data: https:; "
       "style-src 'self' 'unsafe-inline'; script-src 'self'; frame-ancestors 'self'")

GUIDES = {
    "https": [
        steps("Cloudflare",
              "SSL/TLS > Overview: choose Full (Strict). Then SSL/TLS > Edge Certificates: turn on Always Use HTTPS.",
              "SSL/TLS > Overview で Full (Strict) を選び、Edge Certificates で Always Use HTTPS をオンにします。"),
        steps("WordPress",
              "Settings > General: use https:// in both address fields. Then force HTTPS in your hosting panel.",
              "設定 > 一般 の2つのURLを https:// にし、サーバーの管理画面でHTTPS転送を有効にします。"),
        code("Nginx", "return 301 https://$host$request_uri;"),
        code("Apache", "RewriteEngine On\nRewriteCond %{HTTPS} off\n"
                       "RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]"),
    ],
    "tls": [
        steps("Hosting",
              "Open the SSL section of your hosting panel, issue a free certificate and turn on auto-renewal.",
              "サーバー管理画面のSSL設定で無料証明書を発行し、自動更新をオンにします。"),
        steps("Cloudflare",
              "SSL/TLS > Edge Certificates: check that Universal SSL is active for this address.",
              "SSL/TLS > Edge Certificates で、Universal SSL が有効か確認します。"),
        steps("Certbot",
              "Run the commands below on your server to test renewal and list certificates.",
              "サーバーで次のコマンドを実行し、更新テストと証明書の確認をします。"),
        code("", "sudo certbot renew --dry-run\nsudo certbot certificates"),
    ],
    "hsts": [
        steps("Cloudflare",
              "SSL/TLS > Edge Certificates > HTTP Strict Transport Security (HSTS): turn it on once HTTPS works everywhere.",
              "HTTPSが全ページで動くことを確認後、SSL/TLS > Edge Certificates でHSTSをオンにします。"),
        *header_guide("Strict-Transport-Security", "max-age=31536000")[1:],
    ],
    "csp": header_guide("Content-Security-Policy", CSP),
    "frame": header_guide("X-Frame-Options", "SAMEORIGIN"),
    "mime": header_guide("X-Content-Type-Options", "nosniff"),
    "referrer": header_guide("Referrer-Policy", "strict-origin-when-cross-origin"),
    "permissions": header_guide("Permissions-Policy", "camera=(), microphone=(), geolocation=()"),
    "cookies": [
        steps("Cloudflare",
              "Cookies are set by your website, not Cloudflare. Change the settings in your app or server.",
              "Cookieはサイト側で設定されます。アプリまたはサーバーの設定を変更してください。"),
        steps("WordPress",
              "Force HTTPS, then use a security plugin to set Secure, HttpOnly and SameSite=Lax.",
              "HTTPSを強制し、セキュリティプラグインで Secure、HttpOnly、SameSite=Lax を設定します。"),
        code("Nginx", "proxy_cookie_flags ~ secure httponly samesite=lax;"),
        code("Apache", "Header edit Set-Cookie ^(.*)$ $1;HttpOnly;Secure;SameSite=Lax"),
    ],
    "spf": [
        steps("DNS",
              "Add a TXT record for {domain} (name: @). Keep only one SPF record.",
              "{domain} にTXTレコード（名前：@）を追加します。SPFレコードは1つだけにしてください。"),
        code("Google Workspace", "v=spf1 include:_spf.google.com ~all"),
        code("Microsoft 365", "v=spf1 include:spf.protection.outlook.com ~all"),
        steps(OTHER,
              "Ask your email provider for its SPF value. Do not copy another company's record.",
              "メール事業者にSPFの値を確認してください。他社のレコードをコピーしないでください。"),
    ],
    "dmarc": [
        steps("DNS",
              "Add a TXT record named _dmarc for {domain}. Use a mailbox you really have for the reports.",
              "{domain} に _dmarc という名前のTXTレコードを追加します。レポート先は実在するアドレスにしてください。"),
        code(("Step 1: monitor", "手順1：確認"), "v=DMARC1; p=none; rua=mailto:dmarc@{domain}"),
        steps(("Step 2: read", "手順2：分析"),
              "Read the reports for 2 to 4 weeks and make sure your real email passes SPF or DKIM.",
              "2〜4週間レポートを確認し、正規のメールがSPFまたはDKIMに合格していることを確かめます。"),
        code(("Step 3: protect", "手順3：保護"), "v=DMARC1; p=quarantine; rua=mailto:dmarc@{domain}"),
    ],
}


def guide(check_id, lang, domain):
    """Return [(platform, content, is_code)] for one check."""
    rows = []
    for platform, content, is_code in GUIDES[check_id]:
        name = platform if isinstance(platform, str) else pick(platform, lang)
        rows.append((name, pick(content, lang).replace("{domain}", domain), is_code))
    return rows
