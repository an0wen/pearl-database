"""Build the standalone contribution page from the repository TOML schemas."""

import argparse
import json
from pathlib import Path

from schema_utils import load_schemas

ASSETS = Path(__file__).with_name("contribute")


def build(output):
    schemas = load_schemas()
    output.mkdir(parents=True, exist_ok=True)
    schema_json = json.dumps(schemas, ensure_ascii=False).replace("<", r"\u003c")
    template = (ASSETS / "index.html").read_text(encoding="utf-8")
    page = (
        template
        .replace("<!-- FORM_STYLE -->", (ASSETS / "style.css").read_text(encoding="utf-8"))
        .replace("<!-- FORM_SCRIPT -->", (ASSETS / "form.js").read_text(encoding="utf-8"))
        .replace("<!-- FORM_SCHEMAS -->", schema_json)
    )
    (output / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Output directory for the contribution page")
    build(parser.parse_args().output)
