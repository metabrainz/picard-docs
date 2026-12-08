# Scripting Function Pages

The scripting function pages (`functions/func_*.rst`) and their translation files (`_locale/{language}/LC_MESSAGES/functions/func_*.po`) are generated from the documentation built into Picard, so that the descriptions are written, and translated, only once, in Picard.

**Do not edit these files by hand, and do not translate them with Weblate.** The other pages in the `functions` directory (such as `list_by_name.rst` and `list_by_type.rst`) are regular pages.

## Generating the Pages

Run `python generate_function_pages.py` from the root directory of the repository, in an environment where the documentation requirements are installed. The script requires `git` and [uv](https://docs.astral.sh/uv/). It checks out Picard, runs `picard-cli docs show script-functions -f json` for English and for each language in `_locale`, and writes the RST and PO files.

- `--picard-dir`: Picard checkout to use, cloned if missing. Defaults to `$PICARD_DIR`, or `.cache/picard` (ignored by git).
- `--picard-ref`: Revision to use. Defaults to `origin/master`.
- `--no-update`: Use the checkout as it is, without fetching or switching revision.
- `--locale`: Only generate the translations of this language (can be repeated).
- `--verify`: Check that the generated PO files only contain messages that Sphinx extracts from the generated pages.

Languages for which Picard has no translation are left untouched. Pages are only added or updated, never removed.

## Weblate and the POT Files

Because these translations come from Picard, the pages must not be translated on Weblate:

- `python dev_utils.py build pot` removes the `functions/func_*.pot` files after building the templates, and so the PO files of these pages are not merged with them.
- The `functions/func_*` components must not exist in the Weblate project. If the components are created automatically by file discovery, the discovery settings must exclude them.
