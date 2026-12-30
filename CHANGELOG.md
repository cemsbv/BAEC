# Changelog

All notable changes to this project will be documented in this file.

## [0.3.2] - 2026-12-30

### Refactor
- *Measured-settlements*: Allow start_date to be lower than measurements range

## [0.3.1] - 2026-12-30

### Bug Fixes
- *Deploy*: Fix marimo deploy
- *Marimo*: Resolve connection errors for emscripten based build
- *Rod-measurements*: Remove check that measurements for a single point must come from same device

### Documentation
- *Deps*: Bump all docs dependencies

### Features

- *Basetime*:
    -  [**BREAKING**]Add method get_projects_from_basetime_api
    - Add class and method to request data from Basetime Restful-API
- *Marimo*:  [**BREAKING**]Add feature predict the settlement at a given time and release date (#105)

### Miscellaneous Tasks
- *Basetime*: Correct TODO comment
- *Build*: Migrate repo build and ci to use uv

- *Dependencies*:
    - Update pandas to version 3
    -  [**BREAKING**]Set minimum python version to be 3.13
    -  [**BREAKING**]Remove compatibility with python 3.9 since it cannot be tested in ci
- *Deploy*: Lock dependencies when exporting marimo app
- *Deps*: Bump checkout, setup-python and setup-uv to node 24 versions
- *Dev*: Add bacon config to facilitate local development

- *Lint*:
    - Disable save linter summaries in ci
    - Disable legacy github commit status
    - Add validate trivy option to the run_super_linter
    - Enable save super linter summary
    - Add mypy and flake8 to lint configuration in ci
    - Simplyfiy super linter env in ci
- *Test*: Fix test dependencies in ci

### Refactor

- *Basetime*:
    - Rename BaseTimeBucket to BasetimeBucket
    - Refactor attribute names in BasetimeCredentials
    - Refactor BaseTimeBucket and Credentials to be under a basetime module
    -  [**BREAKING**]Remove BasetimeApiGetDataRequest dataclass
    - Refactor get_data_from_basetime_api to have input parameters directly

### Styling
- *All*: Activate mypy and flake8 in linter and solve the found issues
- *Repo*: Format code with new configuration

- *Super-linter*:
    - Simplify super linter lint file to use actually performed validations
    - Make a separate configuration for format and lint using super-linter
    - Add validate black and isort to linter

### Testing

- *Basetime*:
    - Omit basetime bucket test since data seems to be missing in database
    - Add example for basetime api single project and refactor example for single point
    - Test method get_data_from_basetime_api_response
    - Move test_io_basetime.py to an inner folder and rename it

### Build
- *Gh-pages*: Set destination_dir for pages
- Update Dockerfile

## [0.2.2] - 2025-09-02

### Miscellaneous Tasks
- *Marimo*: Install missing dependencies

### Build

- *Marimo*:
    - Uses actions/checkout@v4
    - Update notebook path
    - Update notebook path
    - Set UV_SYSTEM_PYTHON
    - Build and deploy marimo app in job
    - Build and deploy marimo app in job

### Format
- *CHECKOV*: Set top-level permissions

## [0.2.0] - 2025-08-28

### Bug Fixes
- *Actions*: Resolve github actions
- *Basetime*: Catch errors when parsing data
- *Fitcore*: Raise user friendly error
- *Typo*: Fix typo in pyproject.toml

### Documentation
- *Coveralls*: Update coveralls link

### Features
- *Aws*: Allow to set s3bucket, region and company name
- *Fitcore*: Allow user input for model params

- *Gui*:
    - Update in improve figures and tables
    - Add result field to gui
- *Uv*: Migrate from pip-tools to uv

### Miscellaneous Tasks
- [**BREAKING**] Remove `lint` als project optional dependencies

### Performance
- *Basetime*: Revert changes in collection date, use lambda function

### Styling
- *Format*: Format files with super-linter
- *Mypy*: Exclude notebooks folder from mypy

### Build
- *UI*: Initial setup marimo app
- *Actions*: Allow to use uv in system environment

- *Deps*:
    - Bump super-linter from 7 to 8
    - Bump actions/checkout from 4 to 5
- *Docs*: Update ubuntu version

## [0.1.0] - 2024-10-11

### Bug Fixes
- *Plot*: Allow for nan in plot

### Documentation
- Add general pipeline to getting stated page

### Features
- *Baetime*: Initial setup of the BaseTime bucket parser (#31)
- *Example*: Add fitcore to example pipeline
- *Measured_settlement*: Add classes MeasuredSettlement and MeasuredSettlementSeries including plot methods
- *Settlement_rod_measurement*: Add class SettlementRodMeasurement
- *Settlement_rod_measurement_series*: Add SettlementRodMeasurementSeries class to represent a series of measurements for a single settlement rod and update docs
- Add Basetime aws connection (#42)
- Initial setup of FitCoreModelGenerator (#26)
- Add function to parse zbase csv to measurements class

### Miscellaneous Tasks
- *Docs*: Update doc build job
- Add docs deploy job and release job
- Update README
- Set default values for mypy
- Use more descriptive names; resolve comments pr #21
- Setup of initial files for ci linting packaging docs and tests

### Refactor

- *Settlement_rod_measurement*:
    - Refactor names of some attributes of SettlementRodMeasurement, improving docstrings and adding sphinx docs
    - Refactor SettlementRodMeasurement according to comments from Michel (CRUX) and Daniel (BouwRisk)
- [**BREAKING**] Measured settlement series; allow update start measurement
- [**BREAKING**] Rename property to attribute and spilt plot utils

### Styling
- Resolve imported but unused

### Apply

- *#18*:
    - Add plots to SettlementRodMeasurementSeries, add CoordinateReferenceSystems class and refactor attribute names in SettlementRodMeasurement as discussed in comments of PR #18
    - Add note to CoordinateReferenceSystems about NL and modify figure according to PR #18 comments

<!-- CEMS BV. -->
