# BAEC Model Generator SDK

Python SDK to create Model Generators and add them into the BAEC platform.

[![Checked with mypy](https://www.mypy-lang.org/static/mypy_badge.svg)](http://mypy-lang.org/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Imports: isort](https://img.shields.io/badge/%20imports-isort-%231674b1?style=flat&labelColor=ef8336)](https://pycqa.github.io/isort/)
[![Coverage Status](https://coveralls.io/repos/github/cemsbv/BAEC/badge.svg?branch=main)](https://coveralls.io/github/cemsbv/BAEC?branch=main)

This repository is created by [CEMS BV](https://cemsbv.nl/).

# Installation

To install a package in this repository run:

`$ pip install baec`

## ENV VARS

To use `baec` with `FitCore` to fit and predict settlements, add the follow ENV vars to your environment. Or provide them when asked.

```
* NUCLEI_TOKEN
    - Your NUCLEI user token
```

You can obtain your `NUCLEI_TOKEN` on [NUCLEI](https://nuclei.cemsbv.io/#/).
Go to `personal-access-tokens` and create a new user token.

## GUI

```bash
uv sync --extra gui --extra aws
set -a; source ./*.env; set +a

marimo edit ./marimo/baec_basetime_multi/app.py
#marimo edit ./marimo/baec_basetime_single/app.py
#marimo run ./marimo/baec_basetime_single/app.py
#marimo export html-wasm ./marimo/baec_basetime_single/app.py -o build/marimo --mode run
```

# Contribution

## Environment

We recommend developing in Python 3.14 with a clean virtual environment using `uv` as follows::

```bash
uv venv --python=3.14
source .venv/bin/activate
uv sync --all-extras
```

## Documentation

Build the docs:

```bash
uv sync --all-extras
uv run sphinx-build -b html docs public
```

## Format and lint

We format and lint our code with the GitHub
[super-linter](https://github.com/super-linter/super-linter) (black, isort,
flake8, mypy). The linter versions are pinned by the super-linter image, so
they are not part of the project dependencies.

To format locally, run the following from the root directory:

```bash
bash format.sh
```
To lint locally, run the following from the root directory:

```bash
bash lint.sh
```
The output is also written to `lint.log` in the root directory
(ignored by git), so the reported errors can be read back and fixed.
Files ignored by git (e.g. `.venv/`) are skipped.

Commit messages must follow [Conventional Commits](https://www.conventionalcommits.org)
(e.g. `fix(gef): handle empty columns`); super-linter checks them with commitlint
using `commitlint.config.js`.


## UnitTest

Test the software with the use of coverage:

```bash
set -a; source ./*.env; set +a
uv sync --extra test --extra aws
uv run coverage run -m pytest
```

## Dependencies

Development dependencies are locked in `uv.lock` with [uv](https://docs.astral.sh/uv/).
Install everything with:

```bash
uv sync --all-extras
```

To update the locked versions within the ranges defined in `pyproject.toml`, run:

```bash
uv lock --upgrade
```

