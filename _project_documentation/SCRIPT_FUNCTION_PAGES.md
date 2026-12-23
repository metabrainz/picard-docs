# Scripting Function Pages

The scripting function pages (`functions/func_*.rst`) and their translation files (`_locale/{language}/LC_MESSAGES/functions/func_*.po`) are generated from the documentation built into Picard, so that the descriptions are written, and translated, only once, in Picard.

The lists of the functions of each type (`functions/type_*.txt`) are generated too, and included by `functions/list_by_type.rst`.

**Do not edit these files by hand, and do not translate them with Weblate.** The other pages in the `functions` directory (such as `list_by_name.rst` and `list_by_type.rst`) are regular pages. `list_by_type.rst` has the title and the description of each type, and includes the generated list with `.. include:: type_<type>.txt`. When Picard has a new type of function, the generator warns that `list_by_type.rst` does not include the list: add a section to this page.

## Generating the Pages

Run `python generate_function_pages.py` from the root directory of the repository, in an environment where the documentation requirements are installed. The script requires `git` and [uv](https://docs.astral.sh/uv/). It checks out Picard, runs `picard-cli docs show script-functions -f json` for English and for each language in `_locale`, and writes the RST and PO files.

- `--picard-dir`: Picard checkout to use, cloned if missing. Defaults to `$PICARD_DIR`, or `.cache/picard` (ignored by git).
- `--picard-ref`: Revision to use. Defaults to `origin/master`.
- `--no-update`: Use the checkout as it is, without fetching or switching revision.
- `--locale`: Only generate the translations of this language (can be repeated).
- `--verify`: Check that the generated PO files only contain messages that Sphinx extracts from the generated pages.

The PO files only have the headers needed to read them (language and charset), without version or dates, so regenerating them only changes the files whose messages changed.

Languages for which Picard has no translation are left untouched. Pages are only added or updated, never removed.

## Page Layout

The pages follow the structure of the documentation of Picard, which is the reference. The way each element is written in reStructuredText is defined in the template [`_templates/function_page.rst.j2`](../_templates/function_page.rst.j2) (Jinja2, installed with Sphinx), and nowhere else. The lists of the functions of a type use the template [`_templates/function_type_list.rst.j2`](../_templates/function_type_list.rst.j2).

In the template, you can change:

- The directives and markup used for an element, such as `.. note::`, `.. only:: html` or the line block of the header.
- The code block directives and their language.
- The indentation and the blank lines.

The template cannot change:

- The texts, including the labels (`Category:`, `Examples:`, `Since Picard`). They come from Picard and are translated there. A text written in the template would not be translated.
- The elements of a page and their order. They follow Picard, and are defined by `model()` in `generate_function_pages.py`.

After a change of the template, regenerate the pages. The translations are not affected, as long as only the layout changed.

## Choosing the Picard Revision

The generator does not know which documentation branch it runs on, so the Picard revision must match it:

- `main` documents the current version and its upcoming point releases. Use the default, `origin/master`.
- `next_version` (or any branch for an unreleased major version) uses the branch or tag of Picard that holds that version, for example `--picard-ref origin/some-branch`.
- A stable `v{major}.{minor}` branch uses the Picard release tag of that version, for example `--picard-ref release-3.0.6`, so that later changes in Picard are not picked up. Picard release tags are named `release-{major}.{minor}.{patch}`.

The generator prints a warning, and continues, in these cases:

- The documentation branch is `v{major}.{minor}`, and Picard is not at a release tag `release-{major}.{minor}.{patch}`.
- `--no-update` is used with a Picard checkout that has local changes.

When to regenerate:

- After a change to the script function documentation or translations is merged in Picard. The files only change if their messages changed.
- When a new version of Picard is released, before creating the stable version branch. Regenerate on `main` with the release tag, and commit the result.
- When `main` is merged into a stable branch, check that the generated files there still match the tag of that version, and regenerate if they do not.

Commit the generated pages and PO files together, and mention the Picard revision used in the commit message. It is no longer stored in the files, and the generator prints it.

## Weblate and the POT Files

Because these translations come from Picard, the pages must not be translated on Weblate:

- `python dev_utils.py build pot` removes the `functions/func_*.pot` files after building the templates, and so the PO files of these pages are not merged with them.
- The `functions/func_*` components must not exist in the Weblate project. If the components are created automatically by file discovery, the discovery settings must exclude them.

To keep the POT files out of the repository, `_locale/gettext/functions/func_*.pot` is ignored by git, and a pre-commit hook (`no-function-pot`) fails if one is added anyway. If Weblate discovers components with the *Component discovery* add-on, also add these lines to its *Excluded paths*, then delete any existing `functions/func_*` components by hand (an exclusion keeps existing components):

```
_locale/gettext/functions/func_.*\.pot
_locale/[^/]+/LC_MESSAGES/functions/func_.*\.po
```
