# Contributing to PEARL

Run these commands from the repository root. The examples use macOS/Linux shell syntax and Python 3.12, matching the documentation workflow.

## Set up a local environment

For database work and entry checks, create and activate the runtime environment.

```sh
python3.12 -m venv .venv-run
source .venv-run/bin/activate
python -m pip install -r requirements.txt
```

To build the documentation, use the docs environment.

```sh
python3.12 -m venv .venv-docs
source .venv-docs/bin/activate
python -m pip install -r requirements-docs.txt
```

Create each environment once. In a new shell, run its activation command again.

## Regenerate templates and the schema reference

Edit the field definitions in [schemas/](schemas/) and regenerate both sets of files. These scripts need only Python 3.11 or newer.

```sh
python scripts/generate_templates.py
python scripts/generate_schema_docs.py
git diff -- schemas/ data/_template/ docs/source/data_format/reference.rst
```

The first command overwrites the source, EOS, and thermo TOML templates in [data/_template/](data/_template/). Copy the templates you need when adding a new entry. The second command rewrites [the Sphinx field reference](docs/source/data_format/reference.rst). Include the updated templates and reference in the same pull request as the schema changes. See [the schema guide](schemas/README.md) for field definitions and checker options.

## Update and rebuild the documentation

Edit the Sphinx sources in [docs/source/](docs/source/). If the field reference needs an update, edit the schemas first. With the docs environment active, build the HTML.

```sh
python -m sphinx --fail-on-warning --keep-going -b html docs/source docs/build/html
```

Sphinx regenerates the schema reference automatically. To preview the build, open `docs/build/html/index.html` in your browser. The generated HTML is ignored by Git. The [GitHub Pages workflow](.github/workflows/documentation.yml) builds and publishes the site on pushes to `main` or when run manually.

## Generate and open the TOML contribution form

Edit [scripts/contribute/](scripts/contribute/) for changes to the form itself and [schemas/](schemas/) for changes to its field definitions. Generate the standalone page with Python 3.11 or newer.

```sh
python scripts/build_contribute.py docs/build/html/contribute
```

Open `docs/build/html/contribute/index.html` directly in your browser. On macOS, run `open docs/build/html/contribute/index.html`. The page embeds its CSS, JavaScript, and schemas, so it can generate and download TOML files straight from disk without a server or a Sphinx build.

## Check schema changes and new entries

```sh
python -m unittest discover -s tests -p test_schemas.py
python scripts/check_schema_coverage.py
```

The unit tests exercise the schema tooling with temporary fixtures. The coverage checker scans the actual database for field names missing from the schemas and reports TOML parse errors. To check only one metadata kind, append `--kind source`, `--kind eos`, or `--kind thermo` to the checker command.

With the runtime environment active, run the database load check.

```sh
PYTHONPATH=. python tests/test_load.py
```

Look for `All tests passed` in the output. The script can print a failure and still exit with status zero. Use [PEARL_demo.ipynb](PEARL_demo.ipynb) to check that your entry can be found and behaves as expected.
