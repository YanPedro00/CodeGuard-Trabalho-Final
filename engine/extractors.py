"""Converte as três formas de entrada aceitas (código colado, arquivo único,
ou .zip de um pequeno projeto) em um dicionário {caminho: conteúdo} que o
scanner consegue processar.
"""
import io
import os
import zipfile

SKIP_DIRS = {"node_modules", ".git", "__pycache__", "venv", ".venv", "dist", "build"}
ALLOWED_EXTENSIONS = {".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".json", ".env"}
MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 MB por arquivo
MAX_TOTAL_FILES = 500

LANGUAGE_TO_EXTENSION = {
    "python": ".py",
    "javascript": ".js",
    "typescript": ".ts",
}


def _decode(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("utf-8", errors="replace")


def from_pasted_code(code: str, language: str) -> dict[str, str]:
    ext = LANGUAGE_TO_EXTENSION.get(language, ".py")
    return {f"trecho_colado{ext}": code}


def from_single_file(filename: str, content_bytes: bytes) -> dict[str, str]:
    safe_name = os.path.basename(filename)
    return {safe_name: _decode(content_bytes)}


def from_zip(content_bytes: bytes) -> dict[str, str]:
    files: dict[str, str] = {}
    with zipfile.ZipFile(io.BytesIO(content_bytes)) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            if len(files) >= MAX_TOTAL_FILES:
                break

            path = info.filename
            if any(part in SKIP_DIRS for part in path.split("/")):
                continue

            ext = os.path.splitext(path)[1].lower()
            if ext not in ALLOWED_EXTENSIONS:
                continue
            if info.file_size > MAX_FILE_SIZE:
                continue

            with zf.open(info) as f:
                files[path] = _decode(f.read())

    return files
