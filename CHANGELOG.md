# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-15

### Added
- **Multi-selection and bulk actions for Tasks and Notes**:
  - Added `TodoBulkActionView` (`POST /todos/bulk` in `todos/views.py`, `setup/urls.py`) supporting bulk complete and bulk delete with a contextual toolbar, live selection counter, and confirmation modal (`todos/templates/todos/todo_list.html`).
  - Added `NoteBulkActionView` (`POST /notes/bulk` in `notes/views.py`, `setup/urls.py`) supporting bulk delete with a contextual toolbar and confirmation modal (`notes/templates/notes/note_list.html`).
  - Added global multi-selection and touch tap-to-reveal (`.is-active`) JavaScript controllers in `templates/base.html`.
- **Hover- and tap-revealed accessible icon actions**:
  - Added `.btn-icon`, `.hover-reveal-item`, `.hover-actions`, and `<span class="icon-label">` tooltip pills in `templates/base.html`, replacing the solid colored action button stacks in `todos/templates/todos/todo_list.html` and `notes/templates/notes/note_list.html`.
- **Expanded automated test suite (33 tests)**:
  - Added tests for bulk actions, 64-bit integer ID bounds, cross-user isolation, enlarged `NoteForm` textarea, and universal `<span>` descriptions on every button/action across rendered screens (`setup/tests.py`, `todos/tests.py`, `notes/tests.py`).

### Changed
- **Unified `.page-card` UI across all screens**:
  - Updated `todos/templates/todos/todo_list.html`, `notes/templates/notes/note_list.html`, `notes/templates/notes/note_detail.html`, `todo_form.html`, `note_form.html`, `todo_confirm_delete.html`, `note_confirm_delete.html`, `home.html`, `login.html`, `signup.html`, and `password_reset_*.html` (`password_reset_done.html` included) to use theme-aware `.page-card` containers and descriptive `<span>` labels on every button.
- **Taller Note `Conteúdo` editor**:
  - Added `NoteForm` (`notes/forms.py`) with a taller `Textarea` (`rows=16`, `min-height: 360px`) for `NoteCreateView` and `NoteUpdateView`.

### Fixed
- **Ownership hardening**:
  - Added `LoginRequiredMixin` and `for_user` scoping to `TodoCompleteView`, `TodoUpdateView`, `TodoDeleteView`, `NoteUpdateView`, `NoteDeleteView`, and `NoteDetailView`.
- **Global layout, submitter preservation, and table selection**:
  - Merged duplicate `<main>` landmarks into a single `<main class="container py-4">` in `templates/base.html`.
  - Updated the global double-submit handler in `templates/base.html` to mirror `event.submitter` (`data-submitter-mirror="true"`) before disabling submit buttons so named submit buttons (`name="action"`) are preserved in `POST` payloads and cleaned up on `pageshow`.
  - Fixed Bootstrap 5.3 `.table` selected-row cell highlighting (`--bs-table-accent-bg`) and replaced `vh-100` on auth wrappers with `min-height: 75vh`.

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
