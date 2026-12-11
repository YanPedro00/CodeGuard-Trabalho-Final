from engine.scanner import scan_source


def _rule_ids(findings):
    return {f.rule_id for f in findings}


def test_detects_md5_for_password():
    code = "password_hash = hashlib.md5(password.encode()).hexdigest()\n"
    findings = scan_source("auth.py", code)
    assert "SEC-008" in _rule_ids(findings)


def test_does_not_flag_bcrypt():
    code = "password_hash = bcrypt.hashpw(password, bcrypt.gensalt())\n"
    findings = scan_source("auth.py", code)
    assert "SEC-008" not in _rule_ids(findings)


def test_detects_unsafe_yaml_load():
    code = "config = yaml.load(request_body)\n"
    findings = scan_source("config.py", code)
    assert "SEC-009" in _rule_ids(findings)


def test_does_not_flag_safe_yaml_load():
    code = "config = yaml.load(request_body, Loader=SafeLoader)\n"
    findings = scan_source("config.py", code)
    assert "SEC-009" not in _rule_ids(findings)


def test_detects_pickle_loads():
    code = "data = pickle.loads(raw_bytes)\n"
    findings = scan_source("config.py", code)
    assert "SEC-009" in _rule_ids(findings)


def test_detects_wildcard_cors():
    code = "response.headers['Access-Control-Allow-Origin'] = '*'\n"
    findings = scan_source("views.py", code)
    assert "SEC-010" in _rule_ids(findings)


def test_detects_debug_mode_enabled():
    code = "app.run(host='0.0.0.0', debug=True)\n"
    findings = scan_source("app.py", code)
    assert "SEC-011" in _rule_ids(findings)


def test_does_not_flag_debug_mode_disabled():
    code = "app.run(host='0.0.0.0', debug=False)\n"
    findings = scan_source("app.py", code)
    assert "SEC-011" not in _rule_ids(findings)
