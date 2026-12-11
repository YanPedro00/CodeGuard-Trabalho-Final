from flask import Flask, render_template, request

from engine.extractors import from_pasted_code, from_single_file, from_zip
from engine.scanner import scan_files

MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH


@app.route("/")
def index():
    return render_template("upload.html")


@app.route("/scan", methods=["POST"])
def scan():
    files = _extract_input()
    if not files:
        return render_template(
            "upload.html",
            error="Envie um trecho de código, um arquivo ou um .zip para analisar.",
        )

    result = scan_files(files)
    return render_template("results.html", result=result)


def _extract_input() -> dict[str, str] | None:
    zip_file = request.files.get("zip_file")
    if zip_file and zip_file.filename:
        return from_zip(zip_file.read())

    single_file = request.files.get("single_file")
    if single_file and single_file.filename:
        return from_single_file(single_file.filename, single_file.read())

    code = request.form.get("code", "").strip()
    if code:
        language = request.form.get("language", "python")
        return from_pasted_code(code, language)

    return None


if __name__ == "__main__":
    app.run(debug=False)
