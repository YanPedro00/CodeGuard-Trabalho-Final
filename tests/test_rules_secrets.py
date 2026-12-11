from engine.scanner import scan_source


def _rule_ids(findings):
    return {f.rule_id for f in findings}


def test_detects_hardcoded_api_key():
    code = 'API_KEY = "sk_live_51Hh8f9JZQ0abcdEFGhijK"\n'
    findings = scan_source("config.py", code)
    assert "SEC-001" in _rule_ids(findings)


def test_does_not_flag_api_key_from_env():
    code = "API_KEY = os.environ.get('API_KEY')\n"
    findings = scan_source("config.py", code)
    assert "SEC-001" not in _rule_ids(findings)


def test_detects_hardcoded_password():
    code = 'password = "SuperSecret123"\n'
    findings = scan_source("config.py", code)
    assert "SEC-002" in _rule_ids(findings)


def test_detects_credential_in_connection_string():
    code = 'DB_URL = "postgresql://admin:hunter2@db.internal:5432/prod"\n'
    findings = scan_source("config.py", code)
    assert "SEC-002" in _rule_ids(findings)


def test_does_not_flag_password_from_env():
    code = "password = os.environ.get('DB_PASSWORD')\n"
    findings = scan_source("config.py", code)
    assert "SEC-002" not in _rule_ids(findings)


def test_detects_secret_key_in_bracket_config_assignment():
    # Padrão real do Flask: app.config["SECRET_KEY"] = "..."
    code = 'app.config["SECRET_KEY"] = "your-secret-key-here"\n'
    findings = scan_source("app.py", code)
    assert "SEC-001" in _rule_ids(findings)


def test_detects_camelcase_secret_without_key_suffix():
    # Achado real no OWASP NodeGoat: cookieSecret não contém "secret_key" literal
    code = 'cookieSecret: "session_cookie_secret_key_here",\n'
    findings = scan_source("config.js", code)
    assert "SEC-001" in _rule_ids(findings)


def test_detects_camelcase_crypto_key():
    code = 'cryptoKey: "a_secure_key_for_crypto_here",\n'
    findings = scan_source("config.js", code)
    assert "SEC-001" in _rule_ids(findings)


def test_detects_password_with_quoted_dict_key():
    # Padrão dict/JSON: {"password": "admin123"} — chave entre aspas
    code = '    "password": "admin123",\n'
    findings = scan_source("users.py", code)
    assert "SEC-002" in _rule_ids(findings)
