# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.0.1] - 2026-12-03

### Fixed
- **Duplicate form submissions and multiple clicks (`2e62467`)**:
  - Added `DuplicatePostProtectionMiddleware` in `setup/middleware.py` (registered in `setup/settings.py`) using Django's cache (`cache.add`) to block rapid identical `POST` requests from the same user/session within a 3-second window while releasing the lock on validation errors.
  - Added a global client-side submission guard in `templates/base.html` that prevents duplicate `submit` events on valid forms, disables submit buttons with a Bootstrap loading spinner (`.spinner-border`), and restores button states on `pageshow` when navigating via browser back/forward cache (`event.persisted`).
  - Added `data-single-click="true"` double-click protection to the task completion action button in `todos/templates/todos/todo_list.html`.
- **Branch synchronization (`9f025f2`)**:
  - Resolved branch divergence between `main` and `develop` and aligned `develop` with the latest state of `main`.

### Added
- **Automated tests for duplicate-submission protection**:
  - Added duplicate `POST` and validation-retry tests in `notes/tests.py` and `todos/tests.py`.
  - Added template guard assertions in `setup/tests.py` and `todos/tests.py`.
