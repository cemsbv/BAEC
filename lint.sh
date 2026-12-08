#!/bin/bash

docker run --rm \
  -e RUN_LOCAL=true \
  -e DEFAULT_BRANCH=main \
  -e VALIDATE_ALL_CODEBASE=true \
  -e IGNORE_GITIGNORED_FILES=true \
  -e FILTER_REGEX_EXCLUDE='.*(tests|marimo)/.*' \
  -e LINTER_RULES_PATH=. \
  -e PYTHON_BLACK_CONFIG_FILE=pyproject.toml \
  -e PYTHON_ISORT_CONFIG_FILE=pyproject.toml \
  -e PYTHON_MYPY_CONFIG_FILE=pyproject.toml \
  -e PYTHON_FLAKE8_CONFIG_FILE=.flake8 \
  -e TRIVY_SKIP_DIRS=.cemsbox,.venv \
  -e TRIVY_SKIP_FILES=.env \
  -e VALIDATE_PYTHON_BLACK=true \
  -e VALIDATE_PYTHON_ISORT=true \
  -e VALIDATE_PYTHON_MYPY=true \
  -e VALIDATE_PYTHON_FLAKE8=true \
  -e VALIDATE_TRIVY=true \
  -e VALIDATE_CHECKOV=true \
  -e VALIDATE_GIT_COMMITLINT=true \
  -e VALIDATE_PRE_COMMIT=true \
-v "$(pwd)":/tmp/lint ghcr.io/super-linter/super-linter:v9 2>&1 | tee super-linter.log
