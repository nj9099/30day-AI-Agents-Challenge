
from pathlib import Path

def load_text_file(file_path: str) -> str:

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    if not file_path.is_file():
        raise ValueError(
            f"Expected a file, got: {file_path}"
        )

    if file_path.suffix.lower() not in {".md", ".txt"}:
        raise ValueError(
            f"Unsupported file extension: {file_path.suffix}"
        )

    content = file_path.read_text(encoding="utf-8-sig")

    print(repr(content))

    return content
