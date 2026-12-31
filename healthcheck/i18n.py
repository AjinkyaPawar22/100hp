"""All visitor-facing text. Every entry has English and Japanese."""

LANGUAGES = ("en", "ja")

TEXT = {
    # Page
    "site_name": ("100 HP", "100 HP"),
    "title": ("Website Security Health Check", "ウェブサイト セキュリティ健康診断"),
    "headline": ("How much HP does your website have?", "あなたのサイト、残りHPは？"),
    "subtitle": (
        "Every website starts with 100 HP. Weak security settings take some away. "
        "Enter your address to see what is left, and how to win it back.",
        "どのサイトも最初は100 HP。セキュリティ設定が弱いと、HPが減ります。"
        "URLを入力して、残りのHPと回復方法を確認しましょう。"),
    "url_label": ("Website address", "ウェブサイトのURL"),
    "button": ("Check now", "チェックする"),
    "checking": ("Checking...", "確認中..."),
    "note": (
        "Free, no login, and nothing on the website is changed. "
        "Only check a website you own or have permission to check.",
        "無料・ログイン不要。ウェブサイトには何も変更を加えません。"
        "ご自身が所有する、または許可を得たウェブサイトだけを確認してください。"),
    "try_example": ("See an example report", "レポートの例を見る"),
    "theme_switch": ("Switch between light and dark mode", "ライトモードとダークモードを切り替える"),
    "language": ("Language", "言語"),
    "what_we_check": ("What we check", "確認する項目"),
    "footer": (
        "This checks basic public settings only. It is not a full vulnerability assessment.",
        "公開設定の基本チェックです。完全な脆弱性診断ではありません。"),
    "meta_description": (
        "Free English and Japanese website security check for small businesses: HTTPS, headers, "
        "cookies, TLS, SPF and DMARC, with simple fix guides.",
        "小さな会社のための無料ウェブサイト セキュリティ健康診断。HTTPS、ヘッダー、Cookie、TLS、"
        "SPF、DMARCをわかりやすい直し方とともに確認できます。"),
    "scan_steps": (
        "Opening your website|Checking HTTPS|Reading security headers|Checking the certificate|"
        "Checking email records|Preparing your report",
        "ウェブサイトを開いています|HTTPSを確認中|ヘッダーを確認中|証明書を確認中|"
        "メール設定を確認中|レポートを作成中"),

    # Errors
    "error_invalid": (
        "That does not look like a website address. Try something like example.com.",
        "ウェブサイトのURLとして読み取れませんでした。example.com のように入力してください。"),
    "error_dns": (
        "We could not find that website. Check the spelling of the address.",
        "ウェブサイトが見つかりませんでした。URLのつづりを確認してください。"),
    "error_private": (
        "That address is not on the public internet, so we cannot check it.",
        "公開されていないアドレスのため、確認できません。"),
    "error_unreachable": (
        "The website did not respond properly. It may be down or blocking automated checks. "
        "Please try again later.",
        "ウェブサイトから正しい応答がありませんでした。停止中か、自動チェックを拒否している可能性が"
        "あります。しばらくしてからもう一度お試しください。"),
    "error_rate": (
        "Too many checks. Please wait one minute and try again.",
        "チェック回数が多すぎます。1分ほど待ってからもう一度お試しください。"),
    "error_internal": (
        "Something went wrong on our side. Please try again.",
        "こちらの処理で問題が発生しました。もう一度お試しください。"),

    # Report
    "result_for": ("Report for", "チェック結果"),
    "checked_at": ("Checked", "確認日時"),
    "grade": ("Grade", "評価"),
    "hp_label": ("Website health: {score} out of 100 HP", "ウェブサイトの体力：100 HP中 {score} HP"),
    "status_pass": ("Pass", "合格"),
    "status_warn": ("Improve", "改善できます"),
    "status_fail": ("Needs fix", "要改善"),
    "status_unknown": ("Not checked", "未確認"),
    "count_passed": ("passed", "合格"),
    "count_issues": ("to fix or improve", "改善が必要"),
    "count_unknown": ("not checked", "未確認"),
    "verdict_a": ("Excellent. Your basic settings are strong.", "すばらしいです。基本設定はしっかりしています。"),
    "verdict_b": ("Good shape, with a few things to tighten.", "良い状態です。あと少しだけ直しましょう。"),
    "verdict_c": ("Getting there. Fix the top items to level up.", "もう少しです。上位の項目を直しましょう。"),
    "verdict_d": ("Needs care. Start with the basics below.", "注意が必要です。まず基本から直しましょう。"),
    "verdict_f": ("Important basics are missing. Fix one item at a time.",
                  "重要な基本設定が不足しています。1つずつ直しましょう。"),
    "verdict_bad_cert": (
        "Browsers warn visitors away from this website. Fix the certificate first.",
        "ブラウザが訪問者に警告を表示しています。まず証明書を直してください。"),
    "rank": ("Rank", "ランク"),
    "rank_a": ("Shield Master", "シールドマスター"),
    "rank_b": ("Guardian", "ガーディアン"),
    "rank_c": ("Defender", "ディフェンダー"),
    "rank_d": ("Trainee", "トレーニー"),
    "rank_f": ("Rookie", "ルーキー"),
    "badges": ("Badges unlocked", "獲得バッジ"),
    "badge_https": ("HTTPS Hero", "HTTPSヒーロー"),
    "badge_headers": ("Header Master", "ヘッダーマスター"),
    "badge_cookies": ("Cookie Guard", "Cookieガード"),
    "badge_tls": ("Certificate Keeper", "証明書キーパー"),
    "badge_email": ("Email Shield", "メールシールド"),
    "stats": ("Stats", "ステータス"),
    "threat": ("Threat level", "危険度"),
    "risk_low": ("Low risk", "リスク：低"),
    "risk_medium": ("Medium risk", "リスク：中"),
    "risk_high": ("High risk", "リスク：高"),
    "quests": ("Your quests", "クエスト一覧"),
    "quests_intro": ("Complete these to win back HP. The most important one comes first.",
                     "クリアするとHPが回復します。大切なものから順に並んでいます。"),
    "quests_done": ("All quests complete. Nothing to fix!", "すべてクリア！直す項目はありません。"),
    "go_to_quests": ("Start fixing", "直しはじめる"),
    "check_again": ("Check again", "もう一度チェック"),
    "after_quests": ("After your quests", "クエストのあとは"),
    "month_none": ("Check once a month and keep certificate renewal automatic.",
                   "毎月チェックし、証明書の更新を自動にしておきましょう。"),
    "month_email": (
        "Read your DMARC reports, then move from p=none to p=quarantine and finally p=reject.",
        "DMARCレポートを確認しながら、p=noneからp=quarantine、最後にp=rejectへ進めてください。"),
    "month_general": ("Check again after the fixes, save the report and plan the next check.",
                      "修正後に再チェックし、レポートを保存して、次回の確認を予定してください。"),
    "points": ("+{points} HP", "+{points} HP"),
    "owner_dev": ("Website developer", "ウェブサイト開発者"),
    "owner_email": ("Email / DNS admin", "メール・DNS管理者"),
    "who": ("Who can fix it", "担当"),
    "standards": ("Related standards", "関連する基準"),
    "passed_checks": ("Already good ({count})", "問題なし（{count}項目）"),
    "unknown_checks": ("Not checked ({count})", "未確認（{count}項目）"),
    "platform": ("What is your website built with?", "ウェブサイトは何で作られていますか？"),
    "platform_all": ("Not sure, show all", "わからない（すべて表示）"),
    "copy_fixes": ("Copy fix list for my developer", "担当者に送る修正リストをコピー"),
    "help_title": ("Need help with your quests?", "クエストを手伝ってもらう"),
    "help_text": (
        "Copy your results and paste them into any AI chat you already use, such as Claude, ChatGPT "
        "or Gemini. It can guide you step by step. We do not send anything to an AI.",
        "結果をコピーして、いつも使っているAIチャット（Claude、ChatGPT、Geminiなど）に貼り付けると、"
        "手順を1つずつ教えてもらえます。このサイトからAIへの送信はありません。"),
    "copy_ai": ("Copy for my AI", "AI用にコピー"),
    "copied_ai": ("Copied! Now paste it into your AI", "コピーしました！AIに貼り付けてください"),
    "ai_request": (
        "Please help me fix the security settings of my website. I am not a technical person. "
        "Below are the results of a check of its public settings.",
        "私のウェブサイトのセキュリティ設定を直すのを手伝ってください。私は技術者ではありません。"
        "以下は、公開設定をチェックした結果です。日本語で答えてください。"),
    "ai_rules": ("How to help me", "手伝い方のお願い"),
    "ai_rule_steps": (
        "Explain each problem in simple words, then guide me one step at a time. Wait until I say it is done.",
        "問題をやさしい言葉で説明し、手順を1つずつ案内してください。私が「できた」と言うまで待ってください。"),
    "ai_rule_order": ("Start with problem 1. The list is in order of importance.",
                      "問題1から始めてください。大切な順に並んでいます。"),
    "ai_rule_ask": (
        "If you need to know my hosting, DNS or email provider, ask me. If you are not sure where a "
        "setting is, say so instead of guessing.",
        "サーバー、DNS、メールのサービス名が必要なら質問してください。設定の場所に自信がないときは、"
        "推測せずにそう伝えてください。"),
    "ai_rule_backup": ("Before each change, tell me how to undo it, and warn me if it could break my website or email.",
                       "変更の前に元に戻す方法を教え、サイトやメールが止まるおそれがあれば警告してください。"),
    "ai_rule_careful": (
        "Test a Content Security Policy in report-only mode first. Do not make DMARC stricter until I "
        "have checked that my real email passes.",
        "CSPはまずレポート専用モードで試してください。DMARCは、正規のメールが合格すると確認できるまで"
        "厳しくしないでください。"),
    "ai_rule_secrets": ("Never ask me for passwords, API keys or private customer data.",
                        "パスワード、APIキー、顧客の個人情報は絶対に聞かないでください。"),
    "ai_rule_verify": ("After each fix, tell me how to check that it worked.",
                       "修正のたびに、うまくいったか確認する方法を教えてください。"),
    "ai_site": ("My website", "私のウェブサイト"),
    "ai_platform": ("Built with", "使っているもの"),
    "ai_platform_unknown": ("I do not know, please ask me", "わかりません。質問してください"),
    "ai_score": ("Security score", "セキュリティスコア"),
    "ai_problems": ("Problems to fix, most important first", "直す問題（大切な順）"),
    "ai_status": ("Status and points lost", "状態と減点"),
    "ai_found": ("What was found", "確認結果"),
    "ai_why": ("Why it matters", "大切な理由"),
    "ai_goal": ("Goal", "目標"),
    "ai_good": ("Already good, please do not change", "問題なし（変更しないでください）"),
    "ai_unknown": ("Could not be checked", "確認できなかった項目"),
    "handoff_title": ("Website security fixes for {host}", "{host} のセキュリティ修正リスト"),
    "handoff_score": ("Health: {score}/100 HP", "体力：{score}/100 HP"),
    "handoff_report": ("Full report:", "詳しいレポート："),
    "group_connection": ("Secure connection", "安全な接続"),
    "group_browser": ("Browser protection", "ブラウザの保護"),
    "group_email": ("Email protection", "メールの保護"),
    "fix_guide": ("Show how to fix", "直し方を見る"),
    "test_first": ("Back up first, and test on a staging site if you have one.",
                   "先にバックアップを取り、できればテスト環境で確認してください。"),
    "copy_link": ("Copy link", "リンクをコピー"),
    "copy_code": ("Copy", "コピー"),
    "copied": ("Copied", "コピーしました"),
    "print": ("Print / Save PDF", "印刷 / PDF保存"),
}

# id: name, why it matters, how to fix
CHECK_TEXT = {
    "https": (
        ("HTTPS everywhere", "HTTPSの利用"),
        ("HTTPS stops others on the network from reading or changing what visitors see.",
         "HTTPSは、通信の盗み見や改ざんを防ぎます。"),
        ("Serve the whole website over HTTPS and redirect every HTTP address to it.",
         "ウェブサイト全体をHTTPSにし、HTTPからHTTPSへ転送してください。")),
    "tls": (
        ("TLS certificate", "TLS証明書"),
        ("If the certificate is not valid, browsers show a full-page warning instead of your website.",
         "証明書が無効だと、サイトの代わりにブラウザの警告画面が表示されます。"),
        ("Install a valid certificate and turn on automatic renewal.",
         "有効な証明書を設定し、自動更新を有効にしてください。")),
    "hsts": (
        ("Always use HTTPS (HSTS)", "常にHTTPSを使う設定（HSTS）"),
        ("Tells browsers to never open your website over an unsafe connection.",
         "安全でない接続でサイトを開かないよう、ブラウザに伝えます。"),
        ("Add a Strict-Transport-Security header lasting at least 180 days.",
         "180日以上の Strict-Transport-Security ヘッダーを追加してください。")),
    "csp": (
        ("Content Security Policy", "コンテンツ セキュリティ ポリシー（CSP）"),
        ("Limits which scripts can run, so injected code is less likely to harm visitors.",
         "実行できるスクリプトを制限し、不正なコードの被害を減らします。"),
        ("Add a Content-Security-Policy that limits script sources. Test in report-only mode first.",
         "スクリプトの読み込み元を制限するCSPを追加してください。まずレポート専用モードで試しましょう。")),
    "frame": (
        ("Clickjacking protection", "クリックジャッキング対策"),
        ("Stops other websites from hiding your pages in a frame to trick visitors into clicking.",
         "他のサイトがあなたのページを埋め込み、だましてクリックさせることを防ぎます。"),
        ("Add X-Frame-Options, or frame-ancestors in your Content Security Policy.",
         "X-Frame-Options、またはCSPの frame-ancestors を追加してください。")),
    "mime": (
        ("File type protection", "ファイル形式の保護（nosniff）"),
        ("Stops browsers from guessing file types and running a file as code by mistake.",
         "ブラウザがファイル形式を推測し、誤ってコードとして実行することを防ぎます。"),
        ("Add the header X-Content-Type-Options: nosniff.",
         "X-Content-Type-Options: nosniff ヘッダーを追加してください。")),
    "referrer": (
        ("Referrer Policy", "リファラーポリシー"),
        ("Keeps private parts of your page addresses from being shared with other websites.",
         "ページURLの詳しい情報が他のサイトに伝わることを防ぎます。"),
        ("Add the header Referrer-Policy: strict-origin-when-cross-origin.",
         "Referrer-Policy: strict-origin-when-cross-origin ヘッダーを追加してください。")),
    "permissions": (
        ("Camera, mic and location limits", "カメラ・マイク・位置情報の制限"),
        ("Stops embedded content from asking for the camera, microphone or location.",
         "埋め込みコンテンツがカメラ、マイク、位置情報を要求することを防ぎます。"),
        ("Add a Permissions-Policy header that limits camera, microphone and geolocation.",
         "カメラ、マイク、位置情報を制限する Permissions-Policy を追加してください。")),
    "cookies": (
        ("Cookie safety", "Cookieの安全設定"),
        ("Protects login cookies from being stolen or misused.",
         "ログイン用Cookieの盗難や悪用を防ぎます。"),
        ("Set Secure, HttpOnly and SameSite on login cookies.",
         "ログイン用Cookieに Secure、HttpOnly、SameSite を設定してください。")),
    "spf": (
        ("Approved email senders (SPF)", "メール送信元の許可（SPF）"),
        ("Tells other mail servers who may send email for you. Helps keep your email out of spam.",
         "正規の送信元を示し、メールが迷惑メール扱いされにくくなります。"),
        ("Publish exactly one SPF record that lists your senders and ends with ~all or -all.",
         "送信元を記載し、~all または -all で終わるSPFレコードを1つだけ設定してください。")),
    "dmarc": (
        ("Fake email protection (DMARC)", "なりすましメール対策（DMARC）"),
        ("Tells mail servers to stop email from criminals pretending to be your company.",
         "会社になりすましたメールを止めるよう、受信側に伝えます。"),
        ("Publish a DMARC record, then move to p=quarantine or p=reject.",
         "DMARCレコードを設定し、p=quarantine または p=reject へ進めてください。")),
}

DETAILS = {
    "header_found": ("Set correctly.", "正しく設定されています。"),
    "header_missing": ("Not set.", "設定されていません。"),
    "value": ("Current value: {value}", "現在の値：{value}"),
    "https_ok": ("HTTPS is used.", "HTTPSが使われています。"),
    "https_missing": ("Visitors end up on an unsafe HTTP page.", "安全でないHTTPページが表示されます。"),
    "https_no_redirect": ("HTTPS works, but HTTP visitors are not redirected to it.",
                          "HTTPSは使えますが、HTTPからの転送がありません。"),
    "tls_days": ("Valid. {days} days left.", "有効です。残り{days}日。"),
    "tls_expired": ("The certificate has expired.", "証明書の期限が切れています。"),
    "tls_self_signed": ("The certificate is self-signed, so browsers do not trust it.",
                        "自己署名証明書のため、ブラウザに信頼されません。"),
    "tls_wrong_host": ("The certificate belongs to a different address.",
                       "証明書が別のアドレス用のものです。"),
    "tls_missing": ("HTTPS is not available for this page.", "このページではHTTPSを利用できません。"),
    "tls_unverified": ("We could not verify the certificate. An intermediate certificate may be missing.",
                       "証明書を検証できませんでした。中間証明書が不足している可能性があります。"),
    "hsts_short": ("Set, but only for {days} days. Use at least 180.",
                   "設定されていますが、{days}日間だけです。180日以上にしてください。"),
    "csp_ok": ("Set, with strict script sources.", "スクリプトの読み込み元が適切に制限されています。"),
    "csp_weak": ("Set, but it still lets risky scripts run.",
                 "設定されていますが、危険なスクリプトを防ぎきれません。"),
    "csp_report_only": ("Report-only mode: problems are reported but not blocked.",
                        "レポート専用モードのため、まだブロックされません。"),
    "permissions_partial": ("Set, but camera, microphone and location are not all limited.",
                            "設定されていますが、カメラ・マイク・位置情報の一部が制限されていません。"),
    "cookies_none": ("The page sets no cookies.", "このページはCookieを設定していません。"),
    "cookies_ok": ("All cookies are protected.", "すべてのCookieが保護されています。"),
    "cookies_partial": ("Some cookies are missing HttpOnly or SameSite.",
                        "HttpOnlyまたはSameSiteがないCookieがあります。"),
    "cookies_insecure": ("Some cookies can be sent over an unsafe connection.",
                         "安全でない接続でも送信されるCookieがあります。"),
    "record_found": ("Found for {domain}.", "{domain} で見つかりました。"),
    "record_missing": ("Not found for {domain}.", "{domain} で見つかりません。"),
    "record_multiple": ("{domain} has more than one record, so mail servers ignore them.",
                        "{domain} に複数のレコードがあり、無効として扱われます。"),
    "spf_open": ("The record for {domain} lets anyone send email as you.",
                 "{domain} のレコードは、誰でも送信できる設定です。"),
    "spf_neutral": ("The record for {domain} does not reject unknown senders.",
                    "{domain} のレコードは、不明な送信元を拒否しません。"),
    "dmarc_value": ("{domain}: {value}", "{domain}：{value}"),
    "dmarc_invalid": ("The record for {domain} has no valid policy.",
                      "{domain} のレコードに有効なポリシーがありません。"),
    "headers_unknown": ("The website was too slow to answer. This does not affect your score.",
                        "応答が遅く、確認できませんでした。スコアには影響しません。"),
    "dns_unknown": ("The DNS lookup failed. This does not affect your score.",
                    "DNSを確認できませんでした。スコアには影響しません。"),
    "email_shared": ("Not checked: this address belongs to a hosting service. Does not affect your score.",
                     "ホスティングサービスのアドレスのため対象外です。スコアには影響しません。"),
}


def pick(pair, lang):
    return pair[LANGUAGES.index(lang)]


def text(key, lang, **args):
    value = pick(TEXT[key], lang)
    return value.format(**args) if args else value


def detail(result, lang):
    return pick(DETAILS[result.detail], lang).format(**result.args)


def check_text(check_id, lang):
    """Return (name, why, fix)."""
    return tuple(pick(pair, lang) for pair in CHECK_TEXT[check_id])
