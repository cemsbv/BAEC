#!/bin/bash

docker run --rm \
  -e RUN_LOCAL=true \
  -e DEFAULT_BRANCH=main \
  -e VALIDATE_ALL_CODEBASE=true \
  -e LINTER_RULES_PATH=. \
  -e PYTHON_BLACK_CONFIG_FILE=pyproject.toml \
  -e PYTHON_ISORT_CONFIG_FILE=pyproject.toml \
  -e VALIDATE_PYTHON_BLACK=true \
  -e FIX_PYTHON_BLACK=true \
  -e VALIDATE_PYTHON_ISORT=true \
  -e FIX_PYTHON_ISORT=true \
-v "$(pwd)":/tmp/lint ghcr.io/super-linter/super-linter:v9
