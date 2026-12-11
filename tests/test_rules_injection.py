from engine.scanner import scan_source


def _rule_ids(findings):
    return {f.rule_id for f in findings}


def test_detects_sql_injection_fstring():
    code = 'cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")\n'
    findings = scan_source("views.py", code)
    assert "SEC-003" in _rule_ids(findings)


def test_detects_sql_injection_concatenation_js():
    code = 'db.query("SELECT * FROM users WHERE id = " + userId);\n'
    findings = scan_source("views.js", code)
    assert "SEC-003" in _rule_ids(findings)


def test_detects_sql_fstring_built_in_variable_before_execute():
    # Achado real no PyGoat: a f-string é montada numa variável e só
    # passada para .execute() em outra linha.
    code = (
        'sql_query = f"SELECT * FROM users WHERE username=\'{username}\' '
        'AND password=\'{password}\'"\n'
        "result = c.execute(sql_query).fetchone()\n"
    )
    findings = scan_source("views.py", code)
    assert "SEC-003" in _rule_ids(findings)


def test_does_not_flag_parameterized_query():
    code = 'cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))\n'
    findings = scan_source("views.py", code)
    assert "SEC-003" not in _rule_ids(findings)


def test_detects_command_injection_os_system():
    code = 'os.system("rm -rf " + path)\n'
    findings = scan_source("utils.py", code)
    assert "SEC-004" in _rule_ids(findings)


def test_detects_command_injection_shell_true():
    code = 'subprocess.run(cmd, shell=True)\n'
    findings = scan_source("utils.py", code)
    assert "SEC-004" in _rule_ids(findings)


def test_does_not_flag_subprocess_without_shell():
    code = 'subprocess.run(["ls", "-la"], shell=False)\n'
    findings = scan_source("utils.py", code)
    assert "SEC-004" not in _rule_ids(findings)


def test_detects_eval():
    code = 'result = eval(user_input)\n'
    findings = scan_source("utils.py", code)
    assert "SEC-005" in _rule_ids(findings)


def test_does_not_flag_execute_as_eval():
    code = 'cursor.execute("SELECT 1")\n'
    findings = scan_source("utils.py", code)
    assert "SEC-005" not in _rule_ids(findings)
