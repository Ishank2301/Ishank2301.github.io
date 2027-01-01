from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

ALLOWED = {".html", ".css", ".js", ".svg", ".png", ".pdf", ".webp", ".woff2", ".ico", ".jpg"}


def validate(root):
    for p in root.rglob("*"):
        if p.is_symlink() or any(part.startswith(".") for part in p.relative_to(root).parts):
            raise ValueError(f"Hidden file or link: {p.name}")
        if p.is_file() and p.suffix.lower() not in ALLOWED:
            raise ValueError(f"Unexpected release file: {p.name}")
    if not (root / "index.html").is_file() or not list((root / "assets").glob("*.js")):
        raise ValueError("Missing compiled client")


def build(source, dest):
    with TemporaryDirectory() as tmp:
        test = Path(tmp) / "private.ts"
        test.write_text("fixture")
        try:
            validate(test.parent)
        except ValueError as error:
            if "private.ts" not in str(error):
                raise
        else:
            raise AssertionError("Private fixture accepted")
    if dest.exists():
        raise ValueError("Use a fresh output directory")
    web = dest / "web"
    shutil.copytree(source, web, symlinks=True, ignore=shutil.ignore_patterns(".gitkeep", "ai-engineer-portfolio"))
    validate(web)
    for name in ("main.py", "requirements.txt", "vercel.json"):
        shutil.copyfile(Path("inbox") / name, dest / name)


if __name__ == "__main__":
    build(Path("dist"), Path(sys.argv[1]))
