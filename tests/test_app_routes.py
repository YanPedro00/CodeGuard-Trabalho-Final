import io
import os
import zipfile

import pytest

from app import app as flask_app

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


@pytest.fixture
def client():
    flask_app.config.update(TESTING=True)
    with flask_app.test_client() as test_client:
        yield test_client


def _zip_dir(path: str) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        for root, _, filenames in os.walk(path):
            for name in filenames:
                full_path = os.path.join(root, name)
                arcname = os.path.relpath(full_path, path)
                zf.write(full_path, arcname)
    return buffer.getvalue()


def test_index_shows_upload_form(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Analisar código".encode() in response.data


def test_scan_with_pasted_code_detects_hardcoded_secret(client):
    response = client.post(
        "/scan",
        data={
            "language": "python",
            "code": 'API_KEY = "sk_live_51Hh8f9JZQ0abcdEFGhijK"\n',
        },
    )
    assert response.status_code == 200
    assert b"SEC-001" in response.data


def test_scan_without_input_shows_error(client):
    response = client.post("/scan", data={})
    assert response.status_code == 200
    assert "Envie um trecho de código".encode() in response.data


def test_scan_with_zip_upload_finds_all_rules(client):
    zip_bytes = _zip_dir(os.path.join(FIXTURES_DIR, "vulnerable_app"))
    response = client.post(
        "/scan",
        data={"zip_file": (io.BytesIO(zip_bytes), "vulnerable_app.zip")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 200
    for i in range(1, 12):
        assert f"SEC-{i:03d}".encode() in response.data
