from engine.scanner import scan_source


def _rule_ids(findings):
    return {f.rule_id for f in findings}


def test_detects_flask_route_without_auth():
    code = (
        "@app.route('/admin/delete-user', methods=['POST'])\n"
        "def delete_user():\n"
        "    user_id = request.form['id']\n"
        "    db.delete(user_id)\n"
        "    return 'ok'\n"
    )
    findings = scan_source("views.py", code)
    assert "SEC-007" in _rule_ids(findings)


def test_does_not_flag_flask_route_with_login_required():
    code = (
        "@app.route('/admin/delete-user', methods=['POST'])\n"
        "@login_required\n"
        "def delete_user():\n"
        "    user_id = request.form['id']\n"
        "    db.delete(user_id)\n"
        "    return 'ok'\n"
    )
    findings = scan_source("views.py", code)
    assert "SEC-007" not in _rule_ids(findings)


def test_detects_express_route_without_auth():
    code = (
        "router.post('/admin/delete-user', (req, res) => {\n"
        "  db.delete(req.body.id);\n"
        "  res.send('ok');\n"
        "});\n"
    )
    findings = scan_source("routes.js", code)
    assert "SEC-007" in _rule_ids(findings)


def test_does_not_flag_express_route_with_middleware():
    code = (
        "router.post('/admin/delete-user', authenticate, (req, res) => {\n"
        "  db.delete(req.body.id);\n"
        "  res.send('ok');\n"
        "});\n"
    )
    findings = scan_source("routes.js", code)
    assert "SEC-007" not in _rule_ids(findings)


def test_detects_bare_app_get_route_without_auth():
    code = (
        "app.get('/admin/delete-user', (req, res) => {\n"
        "  db.delete(req.query.id);\n"
        "  res.send('ok');\n"
        "});\n"
    )
    findings = scan_source("routes.js", code)
    assert "SEC-007" in _rule_ids(findings)


def test_does_not_flag_app_get_used_as_config_getter():
    # app.get(name) no Express também é usado para LER uma configuração
    # (ex: app.get('trust proxy fn')), não só para registrar rotas — achado
    # real ao escanear o código-fonte do próprio Express.
    code = "var trust = this.app.get('trust proxy fn');\n"
    findings = scan_source("request.js", code)
    assert "SEC-007" not in _rule_ids(findings)
