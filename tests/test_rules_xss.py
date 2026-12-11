from engine.scanner import scan_source


def _rule_ids(findings):
    return {f.rule_id for f in findings}


def test_detects_inner_html_assignment():
    code = 'document.getElementById("out").innerHTML = userComment;\n'
    findings = scan_source("view.js", code)
    assert "SEC-006" in _rule_ids(findings)


def test_detects_dangerously_set_inner_html():
    code = "<div dangerouslySetInnerHTML={{__html: comment}} />\n"
    findings = scan_source("Comment.jsx", code)
    assert "SEC-006" in _rule_ids(findings)


def test_detects_jinja_safe_filter():
    code = "<p>{{ comment | safe }}</p>\n"
    findings = scan_source("comment.html", code)
    assert "SEC-006" in _rule_ids(findings)


def test_does_not_flag_text_content():
    code = 'document.getElementById("out").textContent = userComment;\n'
    findings = scan_source("view.js", code)
    assert "SEC-006" not in _rule_ids(findings)


def test_does_not_flag_jinja_autoescaped_output():
    code = "<p>{{ comment }}</p>\n"
    findings = scan_source("comment.html", code)
    assert "SEC-006" not in _rule_ids(findings)
