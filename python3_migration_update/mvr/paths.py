from pathlib import Path
import os

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_ROOT = Path(os.environ.get("MVR_DATA_DIR", PROJECT_ROOT / "data")).expanduser().resolve()

OUTPUT_ROOT = Path(os.environ.get("MVR_OUTPUT_DIR", PROJECT_ROOT / "outputs")).expanduser().resolve()

def get_input_path(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    return path

def get_output_path(filename):
    path = OUTPUT_ROOT / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
