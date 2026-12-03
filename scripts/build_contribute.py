"""Build the standalone contribution page from the repository TOML schemas."""

import argparse
import json
from pathlib import Path
import shutil

from schema_utils import load_schemas

ASSETS = Path(__file__).with_name("contribute")


def build(output):
    schemas = load_schemas()
    output.mkdir(parents=True, exist_ok=True)
    for asset in ("index.html", "form.js", "style.css"):
        shutil.copyfile(ASSETS / asset, output / asset)
    (output / "schemas.json").write_text(
        json.dumps(schemas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Output directory for the contribution page")
    build(parser.parse_args().output)
