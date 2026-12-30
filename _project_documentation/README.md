# Picard Documentation Project

This directory contains project-maintenance documentation for the MusicBrainz Picard documentation repository. It does not contain the Picard user documentation itself.

The user documentation is authored in ReStructuredText and published at [https://picard-docs.musicbrainz.org](https://picard-docs.musicbrainz.org) (HTML and PDF) via ReadTheDocs. The source is licensed under CC0 1.0.

## Contents

- [Contributing](../.github/CONTRIBUTING.md) — how to propose documentation changes.
- [Project Workflow](PROJECT_WORKFLOW.md) — change, review, translation, and publishing flow.
- [Roles and Responsibilities](ROLES_AND_RESPONSIBILITIES.md) — project roles.
- [Repository Structure](REPOSITORY_STRUCTURE.md) — branch and directory layout.
- [Setup and Processing](SETUP_AND_PROCESSING.md) — ReadTheDocs/Weblate setup, version and translation processing.
- [Publishing the Documentation](PUBLISHING_DOCUMENTATION.md) — when and how versions are published.
- [Developer Utilities](DEV_UTILS.md) — `dev_utils.py` commands.
- [Script Function Pages](SCRIPT_FUNCTION_PAGES.md) — generating the script function documentation pages from Picard.
- [Documentation Style Guide](DOCUMENTATION_STYLE_GUIDE.md) — writing and RST conventions.
- [Website 404 Redirection](WEBSITE_404_REDIRECTION.md) — website 404 handling.

## Notes

- The `main` branch is published as `latest` on ReadTheDocs; `v{major}.{minor}` branches are published as versioned documentation.
- Translation is managed through [Weblate](https://translations.metabrainz.org/projects/picard-docs/).
