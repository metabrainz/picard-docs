#!/usr/bin/env python3
"""Generate the script function pages and their translations from Picard's own documentation.

The English pages (``functions/func_*.rst``) and the translation catalogs of the
pages (``_locale/<lang>/LC_MESSAGES/functions/func_*.po``) are both generated
from the JSON output of ``picard-cli docs show script-functions``, run by uv in
a checkout of Picard. Each message of a catalog is made from the same field of
the English and of the localized JSON, so both stay aligned, and the strings are
translated once, in Picard.

These files must be excluded from the Weblate components of this project.

Usage examples, from the root directory of the repository::

    # Documentation of the current version (the main branch), from the master branch of Picard
    python generate_function_pages.py

    # Documentation of a released version: on the v3.0 branch, use the release tag of Picard
    git switch v3.0
    python generate_function_pages.py --picard-ref release-3.0.6

    # A local checkout of Picard, used as it is (not fetched, not switched to another revision)
    python generate_function_pages.py --picard-dir ~/src/picard --no-update

    # Only one language, and check the catalogs against the messages extracted by Sphinx
    python generate_function_pages.py --locale fr --verify

The Picard revision must match the documentation branch, see
_project_documentation/SCRIPT_FUNCTION_PAGES.md.
"""

from __future__ import annotations

import argparse
import functools
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import NamedTuple

from babel.messages import Catalog
from babel.messages.pofile import (
    read_po,
    write_po,
)
import jinja2


ROOT = Path(__file__).resolve().parent
FUNCTIONS_DIR = ROOT / 'functions'
LOCALE_DIR = ROOT / '_locale'
DEFAULT_PICARD_DIR = ROOT / '.cache' / 'picard'
DEFAULT_PICARD_REPO = 'https://github.com/metabrainz/picard.git'
DEFAULT_PICARD_REF = 'origin/master'

# Headers of the catalogs: only the language and the charset
PO_HEADER = (
    'msgid ""\n'
    'msgstr ""\n'
    '"Language: {locale}\\n"\n'
    '"MIME-Version: 1.0\\n"\n'
    '"Content-Type: text/plain; charset=utf-8\\n"\n'
    '"Content-Transfer-Encoding: 8bit\\n"\n'
)


class GenerationError(Exception):
    """An error which stops the generation, with a message for the user."""


# Markdown to reStructuredText ------------------------------------------------

# Inline constructs, matched in a single pass so that the content of a code span is left alone
_INLINE_RE = re.compile(
    r'`(?P<code>[^`]+)`'
    r'|\*\*(?P<bold>.+?)\*\*'
    r'|\[(?P<text>[^\]]+)\]\((?P<url>[^)]+)\)'
    r'|\\(?P<escaped>[\\`*{}\[\]()$])'
    r'|(?<!\w)_(?P<em>[^_\s](?:[^_]*[^_\s])?)_(?!\w)'
)


def _escape_text(text: str) -> str:
    text = text.replace('\\', '\\\\').replace('*', '\\*').replace('`', '\\`').replace('|', '\\|')
    return re.sub(r'(?<=\w)_(?=\W|$)', r'\\_', text)


def inline(markdown: str) -> str:
    """Convert the inline Markdown used by Picard to reStructuredText."""
    pieces: list[tuple[str, bool]] = []  # (text, is_markup)
    pos = 0
    for match in _INLINE_RE.finditer(markdown):
        if match.start() > pos:
            pieces.append((_escape_text(markdown[pos : match.start()]), False))
        if match.group('code') is not None:
            pieces.append((f'``{match.group("code")}``', True))
        elif match.group('bold') is not None:
            pieces.append((f'**{inline(match.group("bold"))}**', True))
        elif match.group('text') is not None:
            pieces.append((f'`{inline(match.group("text"))} <{match.group("url")}>`__', True))
        elif match.group('escaped') is not None:
            pieces.append((_escape_text(match.group('escaped')), False))
        else:
            pieces.append((f'*{inline(match.group("em"))}*', True))
        pos = match.end()
    if pos < len(markdown):
        pieces.append((_escape_text(markdown[pos:]), False))

    # Inline markup must be separated from the surrounding word characters
    out = []
    for index, (text, is_markup) in enumerate(pieces):
        if is_markup and index and re.search(r'\w$', pieces[index - 1][0]):
            text = '\\ ' + text
        if is_markup and index + 1 < len(pieces) and re.match(r'\w', pieces[index + 1][0]):
            text += '\\ '
        out.append(text)
    return ''.join(out)


def _one_line(text: str) -> str:
    """Join the lines of a paragraph. Only ASCII whitespace is collapsed, to keep non-breaking spaces."""
    return re.sub(r'[ \t\r\n]+', ' ', text).strip(' ')


# Page model ------------------------------------------------------------------


class Node(NamedTuple):
    """An element of a page, with its value in reStructuredText. The layout is in the template.

    The kinds, and their values:

    - ``header``: a tuple of lines (signature, category, version)
    - ``p``, ``label``, ``note``, ``warning``: a text
    - ``ul``: a tuple of items
    - ``codeblock``: lines of code, as they are
    - ``code``: a tuple of examples, each one (script, result)

    The two pages of a function (English and localized) must have the same shape to be paired.
    """

    kind: str
    value: str | tuple


def _blocks(markdown: str) -> list[Node]:
    """Split Markdown into paragraphs, bullet lists and indented code."""
    nodes: list[Node] = []
    for chunk in re.split(r'\n\s*\n', markdown.strip()):
        lines = chunk.splitlines()
        if lines and all(line.startswith('    ') for line in lines):
            nodes.append(Node('codeblock', '\n'.join(line[4:] for line in lines)))
            continue
        text: list[str] = []
        items: list[list[str]] = []
        for line in lines:
            if line.startswith('- '):
                items.append([line[2:]])
            elif items:
                items[-1].append(line.strip())
            else:
                text.append(line)
        if text:
            nodes.append(Node('p', inline(_one_line(' '.join(text)))))
        if items:
            nodes.append(Node('ul', tuple(inline(_one_line(' '.join(item))) for item in items)))
    return nodes


def _header(entry: dict) -> Node:
    """Return the lines at the top of the page: the signature, the category, and the version."""
    fields = entry['fields']
    labels = fields['labels']
    lines = [
        f'**{_escape_text(entry["title"])}**',
        inline(labels['category'].format(category=fields['category']['title'])),
    ]
    since = fields['since']
    if since:
        parts = []
        if since['version']:
            parts.append(labels['since'].format(version=since['version']))
        if since['comment']:
            parts.append(since['comment'])
        if parts:
            lines.append(inline(', '.join(parts)))
    return Node('header', tuple(lines))


def model(entry: dict) -> list[Node]:
    """Return the nodes of the page of a function."""
    fields = entry['fields']
    nodes = [_header(entry), *_blocks(fields['description'])]
    nodes.extend(Node('note', inline(_one_line(note))) for note in fields['notes'])
    nodes.extend(Node('warning', inline(_one_line(warning))) for warning in fields['warnings'])
    if fields['examples']:
        nodes.append(Node('label', f'**{inline(fields["labels"]["examples"])}**'))
        for example in fields['examples']:
            item = (example['script'], example['result'])
            if example['description']:
                nodes.extend(_blocks(example['description']))
            elif nodes[-1].kind == 'code':
                # Consecutive examples without description share a code block
                nodes[-1] = Node('code', nodes[-1].value + (item,))
                continue
            nodes.append(Node('code', (item,)))
    return nodes


def _kind(node: Node) -> tuple:
    """Shape of a node, used to check that two pages can be paired."""
    if node.kind in ('header', 'ul'):
        return (node.kind, len(node.value))
    return (node.kind,)


def _messages(node: Node) -> list[str]:
    """Return the messages of a node, which are its texts. Code is not translated."""
    if node.kind in ('header', 'ul'):
        return list(node.value)
    if node.kind in ('codeblock', 'code'):
        return []
    return [node.value]


def translation_pairs(name: str, nodes: list[Node], other: dict | None) -> list[tuple[str, str]]:
    """Return the (msgid, msgstr) pairs of the translation of a page, from the same function in another language.

    Nothing is returned if the function is missing, or if the two pages do not have the same shape.
    """
    if other is None:
        return []
    other_nodes = model(other)
    if [_kind(node) for node in nodes] != [_kind(node) for node in other_nodes]:
        warn(f'${name}: the structure of the translation differs, not translated')
        return []
    return [
        pair for node, other_node in zip(nodes, other_nodes) for pair in zip(_messages(node), _messages(other_node))
    ]


# Rendering -------------------------------------------------------------------

TEMPLATE_DIR = ROOT / '_templates'
PAGE_TEMPLATE = 'function_page.rst.j2'
TYPE_LIST_TEMPLATE = 'function_type_list.rst.j2'

# Results are aligned in a code block, unless a line is longer than this
ALIGN_MAX_WIDTH = 50


def examples_text(examples: tuple[tuple[str, str | None], ...]) -> str:
    """Return the lines of the examples, with their results aligned.

    An example spanning several lines is separated from the others by an empty line.
    """
    scripts = [script.splitlines() or [''] for script, _result in examples]
    width = max((len(lines[-1]) for lines in scripts if len(lines[-1]) <= ALIGN_MAX_WIDTH), default=0)
    out: list[str] = []
    for index, (lines, (_script, result)) in enumerate(zip(scripts, examples)):
        multiline = len(lines) > 1
        if out and (multiline or len(scripts[index - 1]) > 1):
            out.append('')
        lines = list(lines)
        if result is not None:
            lines[-1] = f'{lines[-1].ljust(width)}  ==>  "{result}"'
        out.extend(lines)
    return '\n'.join(out)


@functools.cache
def _template(name: str) -> jinja2.Template:
    environment = jinja2.Environment(
        loader=jinja2.FileSystemLoader(TEMPLATE_DIR),
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
        undefined=jinja2.StrictUndefined,
    )
    environment.globals['examples_text'] = examples_text
    return environment.get_template(name)


def render_page(name: str, nodes: list[Node]) -> str:
    """Render the page of a function from its nodes, with the template."""
    return _template(PAGE_TEMPLATE).render(name=name, nodes=nodes).rstrip('\n') + '\n'


def render_type_list(names: list[str]) -> str:
    """Render the list of the pages of the functions of a type, to be included in functions/list_by_type.rst."""
    return _template(TYPE_LIST_TEMPLATE).render(names=sorted(names)).rstrip('\n') + '\n'


# Picard ----------------------------------------------------------------------


def _run(command: list[str], check: bool = True, **kwargs) -> subprocess.CompletedProcess:
    """Run a command and return the result, failing if it fails unless `check` is false.

    The output is decoded as UTF-8 whatever the encoding of the console (it is not the one of Python on Windows).
    """
    return subprocess.run(command, check=check, text=True, encoding='utf-8', errors='replace', **kwargs)


def warn(message: str) -> None:
    """Print a warning."""
    print(f'warning: {message}', file=sys.stderr)


def require_commands(*commands: str) -> None:
    """Fail with a message for the user if some of the external commands are not installed."""
    missing = [command for command in commands if shutil.which(command) is None]
    if missing:
        raise GenerationError(f'required command not found in the PATH: {", ".join(missing)}')


def _git(path: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    """Run a git command in a repository, capturing its output."""
    return _run(['git', '-C', str(path), *args], check=check, capture_output=True)


def update_picard(path: Path, repo: str, ref: str, update: bool) -> None:
    """Make sure that a checkout of Picard is available, at `ref` unless `update` is false."""
    if not path.exists():
        print(f'Cloning {repo} into {path}')
        path.parent.mkdir(parents=True, exist_ok=True)
        _run(['git', 'clone', '--filter=blob:none', repo, str(path)])
    elif not (path / 'pyproject.toml').is_file():
        raise GenerationError(f'{path} exists but is not a Picard checkout')
    dirty = bool(_git(path, 'status', '--porcelain', '--untracked-files=no').stdout.strip())
    if not update:
        if dirty:
            warn(f'{path} has local changes, the generated files may not match any revision of Picard')
        return
    if dirty:
        raise GenerationError(f'{path} has local changes, use --no-update to use it as it is')
    print(f'Updating {path} to {ref}')
    _git(path, 'fetch', '--quiet', '--all', '--tags')
    _git(path, 'checkout', '--quiet', '--detach', ref)


def build_picard_locales(path: Path) -> None:
    """Compile the translations of Picard if it has none (they are not stored in git)."""
    if any((path / 'picard' / 'locale').glob('*/LC_MESSAGES/picard.mo')):
        return
    require_commands('msgfmt')  # from gettext
    print('Compiling the translations of Picard')
    _run(['uv', 'run', '--project', str(path), 'python', 'setup.py', 'build_locales'], cwd=path)


def picard_version(path: Path) -> str:
    """Return the version of the checkout."""
    return _git(path, 'describe', '--tags', '--always').stdout.strip()


def check_documentation_version(picard: Path, version: str) -> None:
    """Warn if this documentation is for a released version, and Picard is not at a release of that version.

    The documentation branches of the released versions are named `v{major}.{minor}`, and have to be generated
    from the release tags of Picard `release-{major}.{minor}.{patch}`.
    """
    branch = _git(ROOT, 'rev-parse', '--abbrev-ref', 'HEAD', check=False).stdout.strip()
    match = re.fullmatch(r'v(\d+)\.(\d+)', branch)
    if not match:
        return
    tag = _git(picard, 'describe', '--tags', '--exact-match', check=False).stdout.strip()
    if not tag.startswith(f'release-{match.group(1)}.{match.group(2)}.'):
        warn(
            f'this is the documentation branch {branch}, but Picard is at {version}, '
            f'not at a release tag release-{match.group(1)}.{match.group(2)}.x (see --picard-ref)'
        )


def fetch_json(path: Path, locale: str | None, workdir: Path) -> dict | None:
    """Return the script functions documentation of Picard, or None if the locale is not available."""
    output = workdir / f'functions-{locale or "en"}.json'
    command = [
        'uv',
        'run',
        '--quiet',
        '--project',
        str(path),
        'picard-cli',
        '-c',
        str(workdir / 'picard.ini'),  # a dedicated configuration, to leave the one of the user alone
        '--yes',
        'docs',
        'show',
        'script-functions',
        '-f',
        'json',
        '-o',
        str(output),
    ]
    if locale:
        command += ['-l', locale]
    result = _run(command, check=False, capture_output=True)
    if result.returncode != 0:
        if locale and 'No translation found' in (result.stdout + result.stderr):
            return None
        raise GenerationError(f'picard-cli failed:\n{result.stdout}{result.stderr}')
    data = json.loads(output.read_text(encoding='utf-8'))
    if any('labels' not in entry['fields'] for entry in data['entries']):
        raise GenerationError(
            'this version of Picard does not provide the "labels" and "warnings" fields in its JSON documentation'
        )
    return data


def docs_locales() -> list[str]:
    """Return the languages of this documentation."""
    return sorted(p.name for p in LOCALE_DIR.iterdir() if p.is_dir() and p.name != 'gettext')


# Output ----------------------------------------------------------------------


def catalog_path(locale: str, name: str) -> Path:
    """Return the path of the catalog of a function page."""
    return LOCALE_DIR / locale / 'LC_MESSAGES' / 'functions' / f'func_{name}.po'


def write_catalog(path: Path, locale: str, pairs: list[tuple[str, str]]) -> None:
    catalog = Catalog(
        locale=locale,
        project='MusicBrainz Picard',
        charset='utf-8',
        fuzzy=False,
        header_comment=(
            '# Generated by generate_function_pages.py from the translations of Picard.\n'
            '# Do not edit, and do not translate this file with Weblate.'
        ),
    )
    for msgid, msgstr in pairs:
        if msgstr and msgstr != msgid and msgid not in catalog:
            # The messages contain '%' as text, not as a format specifier
            catalog.add(msgid, msgstr).flags.discard('python-format')
    buffer = io.BytesIO()
    write_po(buffer, catalog, width=76, include_lineno=False, sort_output=False)
    # Replace the headers by the ones needed to read the file, which also keeps the output the same whatever the version of Babel
    text = buffer.getvalue().decode('utf-8')
    text = re.sub(
        r'^msgid ""\nmsgstr ""\n(?:".*\n)+', lambda _match: PO_HEADER.format(locale=locale), text, count=1, flags=re.M
    )
    write_text(path, text)


def write_text(path: Path, text: str) -> None:
    """Write a text file, creating its directory."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8', newline='\n')


def write_type_lists(entries: list[dict]) -> None:
    """Write the lists of the functions of each type, which are included by functions/list_by_type.rst."""
    names_by_type: dict[str, list[str]] = {}
    for entry in entries:
        names_by_type.setdefault(entry['fields']['category']['id'], []).append(entry['name'])
    page = (FUNCTIONS_DIR / 'list_by_type.rst').read_text(encoding='utf-8')
    for function_type, names in names_by_type.items():
        filename = f'type_{function_type}.txt'
        write_text(FUNCTIONS_DIR / filename, render_type_list(names))
        if f'.. include:: {filename}' not in page:
            warn(
                f'functions/list_by_type.rst does not include functions/{filename}, the {function_type} functions are not listed'
            )


def generate(english: dict, localized: dict[str, dict]) -> list[str]:
    """Write the pages and catalogs, and return the names of the generated functions."""
    entries = [entry for entry in english['entries'] if not entry['plugin_id']]
    names = [entry['name'] for entry in entries]

    existing = {p.name[5:-4] for p in FUNCTIONS_DIR.glob('func_*.rst')}
    for name in sorted(existing - set(names)):
        warn(f'functions/func_{name}.rst has no function in Picard, left untouched')

    write_type_lists(entries)

    entries_by_locale = {locale: {e['name']: e for e in data['entries']} for locale, data in localized.items()}
    for entry in entries:
        name = entry['name']
        nodes = model(entry)
        write_text(FUNCTIONS_DIR / f'func_{name}.rst', render_page(name, nodes))
        for locale, by_name in entries_by_locale.items():
            write_catalog(catalog_path(locale, name), locale, translation_pairs(name, nodes, by_name.get(name)))
    return names


def verify(locales: list[str], names: list[str]) -> int:
    """Check that the source strings of the catalogs are the messages Sphinx extracts from the pages."""
    with tempfile.TemporaryDirectory() as tmp:
        command = [sys.executable, '-m', 'sphinx', '-b', 'gettext', '-q', str(ROOT), tmp, '-c', str(ROOT)]
        print('Extracting messages with Sphinx')
        _run(command)
        problems = 0
        for locale in locales:
            for name in names:
                po = catalog_path(locale, name)
                pot = Path(tmp) / 'functions' / f'func_{name}.pot'
                if not po.is_file() or not pot.is_file():
                    continue
                with po.open('rb') as f:
                    ids = {m.id for m in read_po(f) if m.id}
                with pot.open('rb') as f:
                    extracted = {m.id for m in read_po(f) if m.id}
                for msgid in sorted(ids - extracted):
                    problems += 1
                    print(f'{locale}/func_{name}: not extracted by Sphinx: {ascii(msgid[:70])}', file=sys.stderr)
        print(f'{problems} message(s) of the catalogs do not match the pages')
        return 1 if problems else 0


def main(argv: list[str] | None = None) -> int:
    """Run the generator."""
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n', maxsplit=1)[0])
    parser.add_argument(
        '--picard-dir',
        type=Path,
        default=Path(os.environ.get('PICARD_DIR', DEFAULT_PICARD_DIR)),
        help='checkout of Picard, cloned if missing (default: $PICARD_DIR or .cache/picard)',
    )
    parser.add_argument('--picard-repo', default=DEFAULT_PICARD_REPO, help='where to clone Picard from')
    parser.add_argument(
        '--picard-ref', default=DEFAULT_PICARD_REF, help=f'revision to use (default: {DEFAULT_PICARD_REF})'
    )
    parser.add_argument(
        '--no-update', action='store_true', help='use the checkout as it is, without fetching or switching revision'
    )
    parser.add_argument(
        '--locale', action='append', help='only generate the translation of this locale, can be repeated'
    )
    parser.add_argument(
        '--verify', action='store_true', help='check the generated catalogs against the messages extracted by Sphinx'
    )
    args = parser.parse_args(argv)

    try:
        require_commands('git', 'uv')
        picard = args.picard_dir.expanduser().resolve()
        update_picard(picard, args.picard_repo, args.picard_ref, update=not args.no_update)
        build_picard_locales(picard)
        version = picard_version(picard)
        check_documentation_version(picard, version)
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp)
            english = fetch_json(picard, None, workdir)
            localized: dict[str, dict] = {}
            for locale in args.locale or docs_locales():
                data = fetch_json(picard, locale, workdir)
                if data is None:
                    warn(f'Picard has no translation for {locale}, its catalogs are left untouched')
                else:
                    localized[locale] = data
            names = generate(english, localized)
        print(f'Generated {len(names)} pages and {len(localized)} locale(s) from Picard {version}')
        if args.verify:
            return verify(list(localized), names)
    except (GenerationError, subprocess.CalledProcessError) as e:
        print(f'error: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
