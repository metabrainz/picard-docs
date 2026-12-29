#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Python script used to provide development support functions.
"""
# Copyright (C) 2020-2026 Bob Swift
# Copyright (C) 2021 Philipp Wolfer
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301, USA.

# pylint: disable=too-many-lines

import argparse
import glob
import os
import re
import shutil
import subprocess
from subprocess import SubprocessError
import sys
import time
from typing import Generator

# Import error disabled because these modules are not available
# when not running in the uv development environment.
from babel import (  # pylint: disable=import-error
    Locale,
    UnknownLocaleError,
)
import restructuredtext_lint  # pylint: disable=import-error
import xlsxwriter  # pylint: disable=import-error

import conf  # pylint: disable=import-error
from tag_mapping import (  # pylint: disable=import-error
    TAG_COLUMNS,
    TAG_MAP,
    TAG_NOTES,
    TagMapInfo,
)


################################################################################

SCRIPT_NAME = 'Picard Docs Builder Utils'
SCRIPT_VERS = '1.2'
SCRIPT_COPYRIGHT = '2021-2026'
SCRIPT_AUTHOR = 'Bob Swift'

PACKAGE_NAME = 'picard-docs'
PACKAGE_TITLE = 'Picard Docs'

BASE_FILE_NAME = conf.base_filename if hasattr(conf, 'base_filename') and conf.base_filename else 'musicbrainzpicard'
FILE_NAME_ROOT = 'MusicBrainz_Picard'
TAG_MAP_NAME = FILE_NAME_ROOT + '_Tag_Map'
CURRENT_VERSION = conf.version

############################################
#   Translation file processing settings   #
############################################

FILE_TYPES = {'.pot', '.po'}
LOCALE_DIRS = conf.locale_dirs if 'locale_dirs' in conf.__dict__ else ['_locale']
TRANSLATION_KEY_GROUPS = {'msgid', 'msgstr', 'location'}
HEADER_KEYS_TO_IGNORE = '|'.join([
    "Project-Id-Version:",
    "Report-Msgid-Bugs-To:",
    "POT-Creation-Date:",
    "PO-Revision-Date:",
    "Last-Translator:",
    "Language-Team:",
    "Language:",
    "MIME-Version:",
    "Content-Type:",
    "Content-Transfer-Encoding:",
    "Plural-Forms:",
    "Generated-By:",
])
COMMAND_TIMEOUT = 300

################################
#   Regular expressions used   #
################################

RE_TEST_LANGUAGE = re.compile(r'^[a-z]{2}(_[A-Z]([A-Z]{1}|[a-z]{3}){1})?$')

RE_FIND_CODE = re.compile(r'``([^`]*)``')
RE_FIND_URL = re.compile(r'`(.*)\s+<([^>]*)>`_')

#############################
#   Optional output files   #
#############################

STATUS_FILE = 'git_status.txt'
DIFF_FILE = 'git_diff.txt'

######################
#   Linter Options   #
######################

PYTHON_FILES_TO_CHECK = [
    'setup.py',
    'conf.py',
    'dev_utils.py',
    'tag_mapping.py',
    # '_extensions/*.py',
]

#################################################################
#   Sphinx Directives and Roles to ignore while lint checking   #
#################################################################

IGNORE_DIRECTIVES = [
    # Table of Contents
    'toctree',

    # Paragraph Level Markup
    'note', 'warning', 'versionadded', 'versionchanged', 'deprecated',
    'seealso', 'rubic', 'centered', 'hlist',

    # Showing Code Examples
    'highlight', 'code-block', 'literalinclude',

    # Glossary
    'glossary',

    # Meta-information Markup
    'sectionauthor', 'codeauthor',

    # Index-generating Markup
    'index',

    # Including content based on tags
    'only',

    # Tables
    'tabularcolumns',

    # Math
    'math',

    # Grammar production displays
    'productionlist',

    # Command line parameter docs
    'option', 'describe',

    # Specialty directives
    'youtube',
]

IGNORE_ROLES = [
    # Cross-referencing
    'any', 'ref', 'doc', 'download', 'numref', 'envar', 'token',
    'keyword', 'option', 'term', 'index',

    # Math
    'math', 'eq',

    # Semantic Markup
    'abbr', 'command', 'dfn', 'file', 'guilabel', 'kbd', 'mailheader',
    'makevar', 'manpage', 'menuselection', 'mimetype', 'newsgroup',
    'program', 'regexp', 'samp', 'pep', 'rfc',
]

IGNORE_LEXERS = [
    'taggerscript',
    'none',
]

##################################################
#   Text to display when the script is started   #
##################################################

COPYRIGHT_TEXT = f"""\

{SCRIPT_NAME} (v{SCRIPT_VERS})  Copyright (C) {SCRIPT_COPYRIGHT}, {SCRIPT_AUTHOR}
"""

ABOUT_TEXT = f"""\
{COPYRIGHT_TEXT}
This program provides some utility functions to aid in the development
of the {PACKAGE_TITLE} package.

For usage instructions, please use the '--help' option.

This program comes with ABSOLUTELY NO WARRANTY; for details use command
'info warranty'.  This is free software, and you are welcome to redistribute
it under certain conditions.  Please see the GPLv3 license for details.
"""

WARRANTY_TEXT = f"""\
{COPYRIGHT_TEXT}
THERE IS NO WARRANTY FOR THE PROGRAM, TO THE EXTENT PERMITTED BY
APPLICABLE LAW. EXCEPT WHEN OTHERWISE STATED IN WRITING THE COPYRIGHT
HOLDERS AND/OR OTHER PARTIES PROVIDE THE PROGRAM “AS IS” WITHOUT
WARRANTY OF ANY KIND, EITHER EXPRESSED OR IMPLIED, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A
PARTICULAR PURPOSE. THE ENTIRE RISK AS TO THE QUALITY AND PERFORMANCE OF
THE PROGRAM IS WITH YOU. SHOULD THE PROGRAM PROVE DEFECTIVE, YOU ASSUME
THE COST OF ALL NECESSARY SERVICING, REPAIR OR CORRECTION.

IN NO EVENT UNLESS REQUIRED BY APPLICABLE LAW OR AGREED TO IN WRITING
WILL ANY COPYRIGHT HOLDER, OR ANY OTHER PARTY WHO MODIFIES AND/OR
CONVEYS THE PROGRAM AS PERMITTED ABOVE, BE LIABLE TO YOU FOR DAMAGES,
INCLUDING ANY GENERAL, SPECIAL, INCIDENTAL OR CONSEQUENTIAL DAMAGES
ARISING OUT OF THE USE OR INABILITY TO USE THE PROGRAM (INCLUDING BUT
NOT LIMITED TO LOSS OF DATA OR DATA BEING RENDERED INACCURATE OR LOSSES
SUSTAINED BY YOU OR THIRD PARTIES OR A FAILURE OF THE PROGRAM TO OPERATE
WITH ANY OTHER PROGRAMS), EVEN IF SUCH HOLDER OR OTHER PARTY HAS BEEN
ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.

If the disclaimer of warranty and limitation of liability provided above
cannot be given local legal effect according to their terms, reviewing
courts shall apply local law that most closely approximates an absolute
waiver of all civil liability in connection with the Program, unless a
warranty or assumption of liability accompanies a copy of the Program in
return for a fee.
"""

DESCRIPTION = f"{SCRIPT_NAME} (v{SCRIPT_VERS})"

HELP = f"""\
Usage: {os.path.basename(os.path.realpath(__file__))} command [command args] [optional arguments]

Commands:
   clean            Clean the specified target directory
   build            Build the specified target files
   test             Run the specified tests
   status           Show the translation status
   stage            Stage the files for git

   info about       Information about the script
   info warranty    Warranty information about the script
   info languages   Display list of supported languages

Optional Arguments:
  -l LANGUAGE       Specify language for processing
  -h, --help        Show this help message and exit
"""


################################################################################

################################################
#   Custom exceptions used within the script   #
################################################

class CustomError(Exception):
    """Custom base exception for the script.
    """
    def __init__(self, message='Setup Script Error'):
        self.message = message
        super().__init__(self.message)


class CreateDirectoryError(CustomError):
    """Exception when creating a directory.
    """
    def __init__(self, message='Create Directory Error'):
        self.message = message
        super().__init__(self.message)


class CleanDirectoryError(CustomError):
    """Exception when cleaning a directory.
    """
    def __init__(self, message='Clean Directory Error'):
        self.message = message
        super().__init__(self.message)


class RemoveDirectoryError(CustomError):
    """Exception when removing a directory.
    """
    def __init__(self, message='Remove Directory Error'):
        self.message = message
        super().__init__(self.message)


class RemoveFileError(CustomError):
    """Exception when removing a file.
    """
    def __init__(self, message='Remove File Error'):
        self.message = message
        super().__init__(self.message)


class ErrorLintRST():   # pylint: disable=too-few-public-methods
    """Special LintRST error for unhandled exceptions.
    """
    def __init__(self, err_type='INFO', err_line=0, err_message=''):
        self.type = err_type
        self.line = err_line
        self.message = err_message


################################################################################

class SPHINX_():        # pylint: disable=too-few-public-methods
    """Sphinx constants used when building the documentation.
    """
    OPTS = ''
    BUILD = 'sphinx-build'
    INTL = 'sphinx-intl'
    BUILD_DIR = '_build'
    SOURCE_DIR = '.'
    LOCALE_DIR = conf.locale_dirs[0] if conf.locale_dirs else '_locale'
    GETTEXT_DIR = os.path.join(LOCALE_DIR, 'gettext')
    BUILD_TIMEOUT = 300
    BUILD_TARGETS = {
        'html': {'dir': 'html', 'cmd': 'html', 'extra': '-T -W --keep-going -j auto'},
        'pdf': {'dir': 'latex', 'cmd': 'latex', 'extra': '-W --keep-going'},
    }


################################################################################

class Languages():
    """Languages used for the documentation project.
    """
    # pylint: disable=too-few-public-methods

    SPLIT_LANGUAGE = re.compile(r'^\s*([a-zA-Z]+)(_([a-zA-Z]*))*')
    DEFAULT_LANGUAGE = conf.default_language if conf.default_language else 'en'

    LANGUAGES = {DEFAULT_LANGUAGE}
    for item in glob.glob(os.path.join(LOCALE_DIRS[0], '*')):
        if not os.path.isdir(item):
            continue

        testdir = os.path.join(item, 'LC_MESSAGES')
        if not os.path.exists(testdir) or not os.path.isdir(testdir):
            continue

        item = os.path.basename(item)
        if item == 'gettext':
            continue

        re_match = SPLIT_LANGUAGE.match(item)
        if not re_match:
            continue

        LANGUAGES.add(re_match.group(0))

    # --------------------------------------------------------------------------

    @staticmethod
    def name(language_code: str) -> str:
        """Gets the name of the specified language.

        Args:
            language_code (str): Code of the language.

        Returns:
            str: Language name in English and native language.
        """
        parts = language_code.split('_')
        try:
            locale = Locale(parts[0], parts[1]) if len(parts) > 1 else Locale(parts[0])
            return f"{locale.english_name} [{locale.display_name}]"
        except UnknownLocaleError:
            return f"Unknown Language '{language_code}'"


################################################################################

def parse_command_line() -> argparse.Namespace:
    """Parse the command line arguments.
    """
    arg_parser = argparse.ArgumentParser(description=DESCRIPTION)

    subparsers = arg_parser.add_subparsers()

    # Parse command `test`
    parser01 = subparsers.add_parser(
        'test',
        help='Test the files'
    )

    parser01.add_argument(
        'test_targets',
        action='store',
        nargs='+',
        type=str,
        choices=['rst', 'sphinx', 'po', 'fuzzy', 'flake8', 'pylint', 'isort', 'python'],
        help="rst = lint check the rst files; "
             "sphinx = test build of the *.rst files; "
             "po = rudimentary test of RST in *.po files; "
             "fuzzy = fuzzy translations in *.po files; "
             "flake8 = test python files with flake8; "
             "pylint = test python files with pylint; "
             "isort = check python files import sorting; "
             "python = all python tests (isort, flake8 and pylint)"
    )

    parser01.add_argument(
        '-l', '--language',
        action='store',
        nargs='?',
        default='en',
        const='en',
        metavar='LANGUAGE',
        dest='language',
        help="specify language for processing"
    )

    parser01.add_argument(
        '-i', '--ignore-warnings',
        action='store_true',
        dest='test_ignore_warnings',
        help="don't fail on RST warnings"
    )

    parser01.add_argument(
        '-v', '--verbose',
        action='store_true',
        dest='test_verbose',
        help="show verbose information messages"
    )

    # Parse command `build`
    parser02 = subparsers.add_parser(
        'build',
        help='Build the files'
    )

    parser02.add_argument(
        'build_targets',
        action='store',
        nargs='+',
        choices=['map', 'contributors', 'pot', 'po', 'html', 'pdf', 'all'],
        help="map = build tag map files; "
             "contributors = acknowledgements page; "
             "pot = build translation template files; "
             "po = build translation files; "
             "html = build html files; "
             "pdf = build pdf file; "
             "all = build all files"
    )

    parser02.add_argument(
        '-l', '--language',
        action='store',
        nargs='?',
        default='en',
        const='en',
        metavar='LANGUAGE',
        dest='language',
        help="specify language for processing"
    )

    # Parse command `clean`
    parser03 = subparsers.add_parser(
        'clean',
        help='Reset the build directories'
    )

    parser03.add_argument(
        'clean_targets',
        action='store',
        nargs='+',
        choices=['mo', 'build', 'html', 'pdf', 'all'],
        help="mo = remove all compiled MO files; "
             "build, html, pdf = clean build directory; "
             "all = clean all build targets"
    )

    # Parse command `stage`
    parser04 = subparsers.add_parser(
        'stage',
        help='Stage files for git'
    )

    parser04.add_argument(
        '-g',
        action='store_true',
        dest='git_stage',
        default=True,
        help=argparse.SUPPRESS
    )

    parser04.add_argument(
        '-r', '--rst',
        action='store_true',
        dest='stage_rst',
        help="also stage rst files"
    )

    parser04.add_argument(
        '-d', '--dry-run',
        action='store_true',
        dest='dryrun',
        help="don't stage the files (report only)"
    )

    # Used for debugging
    parser04.add_argument(
        '-f', '--files-save',
        action='store_true',
        dest='save_files',
        help="save the git output to files"
    )

    # Parse command `status`
    parser05 = subparsers.add_parser(
        'status',
        help='Show the translation status for the specified locale'
    )

    parser05.add_argument(
        'status_locale',
        action='store',
        nargs='+',
        metavar='LOCALE',
        help="locale for processing"
    )

    # Parse command `info`
    parser99 = subparsers.add_parser(
        'info',
        help='Display project information'
    )

    parser99.add_argument(
        'info_type',
        action='store',
        choices=['about', 'languages', 'warranty'],
        help="about = info about the script; "
             "languages = list of supported languages; "
             "warranty = warranty of the script"
    )

    args = arg_parser.parse_args()
    return args


################################################################################

def make_plural(count: int) -> str:
    """Makes plural suffix string.

    Args:
        count (int): Count of items.

    Returns:
        str: 's' if count is not 1, else empty string.
    """
    return '' if count == 1 else 's'


################################################################################

def exit_with_code(exit_code: int = 0) -> None:
    """Print and exit with the specified exit code.

    Keyword Arguments:
        exit_code {int} -- Exit code to use (default: 0)
    """
    print(f'\nExit Code: {exit_code}\n')
    sys.exit(exit_code)


################################################################################

def python_files_to_check() -> Generator[str, None, None]:
    """Provide expanded list of python files to check.

    Yields:
        str: Path and name of file.
    """
    for filepath in PYTHON_FILES_TO_CHECK:
        yield from glob.glob(filepath, recursive=True)


################################################################################

class LintRST():    # pylint: disable=too-many-instance-attributes
    """Lint the restructured text (RST) files.
    """

    RE_TEST_DIRECTIVE_1 = re.compile(r'^No directive entry for "([^"]+)')
    RE_TEST_DIRECTIVE_2 = re.compile(r'^.*directive type "([^"]+)".*$')
    RE_TEST_DIRECTIVE_3 = re.compile(r'^.*No Pygments lexer found for "([^"]+)".*$')

    RE_TEST_ROLE_1 = re.compile(r'^No role entry for "([^"]+)')
    RE_TEST_ROLE_2 = re.compile(r'^.*role "([^"]+)".*$')

    # --------------------------------------------------------------------------

    def __init__(self, verbose: bool = False, fail_on_warnings: bool = True) -> None:
        """Provides an instance of the "restructuredtext-lint" linter.

        Args:
            verbose (bool, optional): Print verbose output for each file checked. Defaults to False.
            fail_on_warnings (bool, optional): Fail if any warnings are found. Defaults to True.
        """
        self.verbose = verbose
        self.fail_on_warnings = fail_on_warnings
        self.checked_count = 0
        self.warning_count = 0
        self.error_count = 0
        self.info_count = 0
        self.untested = 0
        self.linter = restructuredtext_lint

    # --------------------------------------------------------------------------

    def process_error(self, err: ErrorLintRST) -> str:
        """Print the error information and increment the appropriate error counter.

        Args:
            err (restructuredtext_lint error): Restructured text linter error object.
        """
        if err.type == 'WARNING':
            self.warning_count += 1
        elif err.type == 'INFO':
            self.info_count += 1
        elif err.type == 'UNTESTED':
            self.untested += 1
        else:
            # Includes 'ERROR' and 'SEVERE'
            self.error_count += 1

        return '' if err.type == 'INFO' and not self.verbose else f'\n   [{err.type}] Line {err.line}: {err.message}'

    # --------------------------------------------------------------------------

    def check_file(self, file_name: str) -> None:  # pylint: disable=too-many-branches
        """Lint check the specified file, printing the findings to the console.

        Arguments:
            file_name {str} -- Path and name of the file to check
        """
        self.checked_count += 1
        if not os.path.isfile(file_name):
            print(f"{file_name}{self.process_error(ErrorLintRST('ERROR', 0, 'File not found'))}\n")
            return

        err_text = ''
        try:
            errs = self.linter.lint_file(file_name) or []
            for err in errs:
                if err.type == 'INFO':
                    if not self.verbose:
                        # Ignore this error message and continue testing
                        continue
                    m = self.RE_TEST_DIRECTIVE_1.match(err.message)
                    if m and m.group(1) in IGNORE_DIRECTIVES:
                        continue
                    m = self.RE_TEST_ROLE_1.match(err.message)
                    if m and m.group(1) in IGNORE_ROLES:
                        continue
                elif err.type == 'WARNING':
                    m = self.RE_TEST_DIRECTIVE_3.match(err.message)
                    if m and m.group(1) in IGNORE_LEXERS:
                        continue
                elif err.type in {'ERROR', 'SEVERE'}:
                    m = self.RE_TEST_DIRECTIVE_2.match(err.message)
                    if m and m.group(1) in IGNORE_DIRECTIVES:
                        continue
                    m = self.RE_TEST_ROLE_2.match(err.message)
                    if m and m.group(1) in IGNORE_ROLES:
                        continue
                err_text += self.process_error(err)

        except UnicodeDecodeError:
            err_text += self.process_error(ErrorLintRST('UNTESTED', 0, 'Unable to check because of unmapped unicode characters.'))

        except IOError as ex:
            err_text += self.process_error(ErrorLintRST('ERROR', 0, f'Error reading file. ({ex})'))

        if err_text:
            print(f"{file_name}{err_text}\n")

    # --------------------------------------------------------------------------

    def check(self, root_dir: str) -> int:
        """Check all files in the specified directory, including files in subdirectories.

        Arguments:
            root_dir {str} -- Path to the root directory to check

        Returns:
            {int} -- Error code 1 if check failed, otherwise 0.
        """
        skip_dirs = {'.venv', '.git', '_build', '__pycache__', 'node_modules'}
        for dir_name, subdir_list, file_list in os.walk(root_dir):
            subdir_list[:] = [d for d in subdir_list if d not in skip_dirs]
            for fname in file_list:
                if str(fname).lower().endswith('.rst'):
                    self.check_file(os.path.join(dir_name, fname))

        text = (
            f'Checked {self.checked_count:,} files.  '
            f'Errors: {self.error_count:,}  '
            f'Warnings: {self.warning_count:,}  '
            f'Untested: {self.untested:,}  '
        ) + ('' if not self.verbose else f'Info: {self.info_count:,}')
        print(f"{text.strip()}")

        err = self.error_count + (self.warning_count if self.fail_on_warnings else 0)
        return 1 if err > 0 else 0


##############################################################################

class POCheck():
    """Check for restructured text errors in the translation *.po files.
    """

    def __init__(self) -> None:
        """Provides an instance of the "POCheck" class.
        """
        self.warning_count = 0
        self.file_count = 0
        self.line_count = 0
        self.bad_files = []
        self.filename = ''
        self.filename_written = False

    # --------------------------------------------------------------------------

    def get_lines(self, file_lines: list[str]) -> dict[int, str]:
        """Assemble the content into full lines for testing.

        Args:
            file_lines (list): List of the lines read from the *.po file

        Returns:
            dict: Dictionary of assembled lines by starting line number in the file.
        """
        tx_lines = {}
        line_number = 0
        build_line = False
        temp_line_text = ''
        temp_line_number = 0
        for file_line in file_lines:
            line_number += 1
            if build_line:
                if re.match(r'^".*"$', file_line):
                    temp_line_text += file_line[1:-2]
                else:
                    tx_lines[temp_line_number] = temp_line_text
                    build_line = False
            if file_line and not build_line:
                if re.match(r'^(msgid|msgstr)', file_line):
                    temp_line_number = line_number
                    temp_line_text = ''
                    build_line = True
        if build_line:  # Catch case where line ends on the last line of a msgstr entry
            tx_lines[temp_line_number] = temp_line_text
        self.line_count += len(tx_lines)
        return tx_lines

    # --------------------------------------------------------------------------

    def write_warning(self, message: str) -> None:
        """Add message to file processing output.

        Args:
            message (str): Message to add
        """
        if not self.filename_written:
            self.bad_files.append('')
            self.bad_files.append(f'File: {self.filename}')
            self.filename_written = True
        self.warning_count += 1
        self.bad_files.append('  ' + message)

    # --------------------------------------------------------------------------

    def check_line(self, line_number: int, content: str) -> None:   # pylint: disable=too-many-branches
        """Check the line for restructured-text errors.

        Args:
            line_number (int): Line number of the start of the assembled line
            content (str): The assembled line to check
        """
        if re.search(r"`[^`_]+`\s+_", content) or re.search(r"`[^`']*'\s*_", content):
            self.write_warning(f'[L{line_number}]: Link')
        if re.search(r"</", content) or re.search(r":(doc|ref):`/", content):
            self.write_warning(f'[L{line_number}]: Absolute Link')
        for item in IGNORE_DIRECTIVES:
            if re.search(r"\.\.\s+" + item + r"\s+::", content):
                self.write_warning(f'[L{line_number}]: Directive "{item}"')
        for item in IGNORE_ROLES:
            if re.search(r":\s+" + item + r":", content) \
               or re.search(r":" + item + r"\s+:", content) \
               or re.search(r":" + item + r":\s+`", content) \
               or re.search(r"[^\:]+" + item + r":`", content):
                self.write_warning(f'[L{line_number}]: Role "{item}"')
        links = re.findall(r"`([^`]*)`_", content)
        for item in ['doc', 'download', 'numref', 'ref']:
            links.extend(re.findall(r":" + item + r":`([^`]*)`", content))
        for item in links:
            if (
                item.count('<') != item.count('>')
                or '<>' in item
                or re.search(r"\S<", ' ' + item)
                or re.search(r"<\S*\s+.*>", item)
            ):
                self.write_warning(f'[L{line_number}]: Link "{item}"')
        indices = re.findall(r":index:`[^<]*<([^>]*)>", content)
        for item in indices:
            if re.search(r"\s+(,|;)", item):
                self.write_warning(f'[L{line_number}]: Index "{item}"')
        backticks = content.count('`') % 2
        if backticks:
            self.write_warning(f'[L{line_number}]: Backtick Mismatch')
            return
        backticks_open = False
        lastchar = ''
        nextchar = ''
        ccount = 0
        for char in content:
            ccount += 1
            if char == '`':
                backticks_open = not backticks_open
                nextchar = content[ccount] if len(content) > ccount else ''
                if backticks_open:
                    if lastchar and nextchar and nextchar != '`' and re.search(r"[a-zA-Z0-9]+", lastchar):
                        self.write_warning(f'[L{line_number},C{ccount}]: Backtick Open "{lastchar + char + nextchar}"')
                        break
                else:
                    if lastchar != '`' and nextchar and re.search(r"[a-zA-Z0-9]+", nextchar):
                        self.write_warning(f' [L{line_number},C{ccount}]: Backtick Close "{lastchar + char + nextchar}"')
                        break
            lastchar = char

    # --------------------------------------------------------------------------

    def check(self, locale_dir: str, filetype: str = 'po', fuzzy: bool = False) -> None:
        """Check all translation *.po files in the specified directory and subdirectories.

        Args:
            locale_dir (str): The directory containing the translation files to check
            filetype (str): The type of files (file extension) to check (default: 'po')
            fuzzy (bool): Whether to include fuzzy translations in the check (default: False)
        """
        # pylint: disable=too-many-branches
        if not (os.path.exists(locale_dir) and os.path.isdir(locale_dir)):
            return
        print(f"\nTesting restructured-text in *.{filetype} files.\nStarting root directory: {locale_dir}\n")
        self.bad_files = []
        if os.path.isdir(locale_dir):
            for dir_name, _subdir_list, file_list in sorted(os.walk(locale_dir)):
                if '.pytest_cache' in dir_name:
                    continue
                for file_name in sorted(file_list):
                    if re.match(r'.*\.' + filetype + '$', file_name, re.IGNORECASE):
                        self.file_count += 1
                        filename = os.path.join(dir_name, file_name)
                        self.filename_written = False
                        print(f"{(filename + ' ' * 80)[:79]}\r", end='', flush=True)
                        self.filename = filename
                        if fuzzy:
                            with open(filename, 'r', encoding='utf8') as f:
                                content = f.readlines()
                                # Don't consider header section
                                while content and content[0].strip():
                                    content.pop(0)
                                if '#, fuzzy' in ''.join(content):
                                    self.bad_files.append(f"Fuzzy Translation: {filename}")
                            continue
                        content = {}
                        with open(filename, 'r', encoding='utf8') as f:
                            content = self.get_lines(f.readlines())
                        for key in sorted(content):
                            self.check_line(key, content[key])
            print(' ' * 79 + '\r', end='', flush=True)
        if fuzzy:
            self.warning_count = len(self.bad_files)
            print(
                f"Checked {self.file_count:,} file{make_plural(self.file_count)}."
            )
            if self.bad_files:
                print("")
                for item in self.bad_files:
                    print(item)
            print(f"\nFound {self.warning_count:,} translation file{make_plural(self.warning_count)} to check.")
            if self.warning_count:
                exit_with_code(1 if self.warning_count else 0)
            return

        print(
            f"Checked {self.line_count:,} line{make_plural(self.line_count)} in {self.file_count:,} file{make_plural(self.file_count)}.  "
            f"Found {self.warning_count:,} issue{make_plural(self.warning_count)} to check."
        )
        if self.bad_files:
            print("\nCheck the following for errors:")
            for item in self.bad_files:
                print(item)
        if self.warning_count:
            exit_with_code(1 if self.warning_count else 0)


################################################################################

def show_help() -> None:
    """Print the help screen.
    """
    print(f"\n{HELP}")


################################################################################

def run_sphinx_test(language: str = '') -> None:
    """Perform a trial build using Sphinx with all warnings enabled.

    Keyword Arguments:
        language {str} -- Language to use for the build (default: '')
    """
    print('\nSphinx test build.\n')
    if not (language and language in Languages.LANGUAGES):
        language = Languages.DEFAULT_LANGUAGE
    if language == Languages.DEFAULT_LANGUAGE:
        language_option = ''
    else:
        language_option = '-D language=' + language
    junk_dir = '_junk'
    command = f"{SPHINX_.BUILD} -b dummy -W --keep-going {SPHINX_.SOURCE_DIR} {junk_dir} {language_option}".strip().replace('  ', ' ')
    exit_code = subprocess.run(command, shell=True, check=False, capture_output=False, timeout=SPHINX_.BUILD_TIMEOUT).returncode
    remove_dir(junk_dir)
    if exit_code:
        exit_with_code(exit_code)
    print()


################################################################################

def run_lint(root_dir: str, verbose: bool = False, fail_on_warnings: bool = True) -> None:
    """Check the RST files in the specified directory and subdirectories.

    Arguments:
        root_dir {str} -- Path to the root directory to check

    Keyword Arguments:
        verbose {bool} -- Determines whether verbose output is displayed (default: {False})
        fail_on_warnings {bool} -- Determines whether warnings will cause the check to return a failed status (default: {False})
    """
    print(f'\nLint checking all RST files starting in the "{root_dir}" directory.\n')
    linter = LintRST(verbose=verbose, fail_on_warnings=fail_on_warnings)
    if linter.check(root_dir):
        exit_with_code(1)


################################################################################

def run_pylint() -> None:
    """Check the Python code using pylint.
    """
    print("\nChecking the python files with pylint.\n")
    exit_code = 0
    for filename in python_files_to_check():
        print(f'pylint: {filename}', end='', flush=True)
        command = f'pylint {filename}'
        result = subprocess.run(command, shell=True, check=False, capture_output=True, timeout=SPHINX_.BUILD_TIMEOUT)
        exit_code = max(exit_code, result.returncode)
        text = ['[Error]']
        text.extend(result.stdout.decode('utf-8').splitlines()[:-4])
        text = ('\n'.join(text) + '\n') if result.returncode else '[Okay]'
        print(f"  {text}")
    if exit_code:
        exit_with_code(exit_code)


################################################################################

def run_flake8() -> None:
    """Check the Python code using flake8.
    """
    print("\nChecking the python files with flake8.\n")
    exit_code = 0
    for filename in python_files_to_check():
        print(f'flake8: {filename}', end='', flush=True)
        command = f'flake8 {filename}'
        result = subprocess.run(command, shell=True, check=False, capture_output=True, timeout=SPHINX_.BUILD_TIMEOUT)
        exit_code = max(exit_code, result.returncode)
        text = ['[Error]']
        text.extend(result.stdout.decode('utf-8').splitlines()[:-1])
        text = ('\n'.join(text) + '\n') if result.returncode else '[Okay]'
        print(f"  {text}")
    if exit_code:
        exit_with_code(exit_code)


################################################################################

def run_isort() -> None:
    """Check the Python code using isort.
    """
    print("\nChecking the python files with isort.\n")
    exit_code = 0
    for filename in python_files_to_check():
        print(f'isort: {filename}', end='', flush=True)
        command = f'isort -c {filename}'
        result = subprocess.run(command, shell=True, check=False, capture_output=True, timeout=SPHINX_.BUILD_TIMEOUT)
        print(('\n' + result.stderr.decode('utf-8').strip() + '\n') if result.returncode else '  [Okay]')
        exit_code = max(exit_code, result.returncode)
    if exit_code:
        exit_with_code(exit_code)


################################################################################

def create_directory(dir_path: str, dir_name: str) -> None:
    """If the specified directory does not exist, it will be created.  Includes multiple
    checks for success to accommodate race condition in Windows.

    Arguments:
        dir_path {str} -- Path to the directory to create
        dir_name {str} -- Name of the directory type (e.g.: 'html')
    """
    if not os.path.exists(dir_path):
        try:
            print(f'Creating the {dir_name} directory: {dir_path}')
            os.makedirs(dir_path)
            counter = 50
            # Multiple checks for success to accommodate race condition in Windows
            while counter and not os.path.exists(dir_path):
                counter -= 1
                time.sleep(.2)
            if not counter:
                raise CreateDirectoryError
        except (CustomError, OSError) as ex:
            print(f"\nError creating the {dir_name} directory: {dir_path}")
            print(f"Error message: {ex}\n")
            exit_with_code(1)


################################################################################

def clean_directory(dir_path: str, dir_name: str, create_dir: bool = True) -> None:
    """Removes all files and subdirectories for the specified directory.  If the specified
    directory does not exist, it will be created.  Includes multiple checks for success to
    accommodate race condition in Windows.

    Arguments:
        dir_path {str} -- Path to the directory to clean
        dir_name {str} -- Name of the directory type (e.g.: 'html')
        create_dir {bool} -- If True, the directory will be created if it does not exist (default: True)
    """
    if os.path.exists(dir_path):
        if os.path.isdir(dir_path):
            print(f'Emptying the {dir_name} directory: {dir_path}')
            if not os.listdir(dir_path):
                return
            err = None
            tries = 5
            while tries > 0:
                tries -= 1
                err = None
                if os.path.exists(dir_path):
                    try:
                        shutil.rmtree(dir_path)
                    except (shutil.Error, PermissionError, OSError) as ex:
                        err = ex
                        time.sleep(.2)
                        continue
                    # Multiple checks for success to accommodate race condition in Windows
                    counter = 50
                    while counter and os.path.exists(dir_path):
                        counter -= 1
                        time.sleep(.2)
                    if not counter:
                        err = CleanDirectoryError()
                        continue
                tries = 0
            if err:
                print(f"\nError removing the {dir_name} directory: {dir_path}")
                print(f"Error message: {err}\n")
                exit_with_code(1)
        else:
            print(f"\nThe {dir_name} directory is not a directory: {dir_path}\n")
            exit_with_code(1)
    if create_dir and not os.path.exists(dir_path):
        create_directory(dir_path=dir_path, dir_name=dir_name)


################################################################################

def remove_dir(dir_path: str) -> None:
    """Remove the specified directory.  Includes multiple checks for success to accommodate race
    condition in Windows.

    Arguments:
        dir_path {str} -- Path of directory to remove
    """
    if os.path.exists(dir_path):
        if os.path.isdir(dir_path):
            clean_directory(dir_path, 'temporary build', create_dir=False)
            err = None
            tries = 5
            while tries > 0:
                tries -= 1
                err = None
                if os.path.exists(dir_path):
                    try:
                        os.rmdir(dir_path)
                    except (shutil.Error, PermissionError) as ex:
                        err = ex
                        time.sleep(.2)
                        continue
                    counter = 50
                    # Multiple checks for success to accommodate race condition in Windows
                    while counter and os.path.exists(dir_path):
                        counter -= 1
                        time.sleep(.2)
                    if not counter:
                        err = RemoveDirectoryError()
                        continue
                tries = 0
            if err:
                print(f"\nError removing the directory: {dir_path}")
                print(f"Error message: {err}\n")
                exit_with_code(1)
        else:
            print(f'\nUnable to remove (not a directory): {dir_path}\n')
            exit_with_code(1)


################################################################################

def remove_file(file_path: str) -> None:
    """Removes the specified file.  Includes multiple checks for success to accommodate race
    condition in Windows.

    Arguments:
        file_path {str} -- File to remove.
    """
    if os.path.exists(file_path):
        if os.path.isfile(file_path):
            err = None
            tries = 5
            while tries > 0:
                tries -= 1
                err = None
                if os.path.exists(file_path):
                    try:
                        os.remove(file_path)
                    except (shutil.Error, PermissionError) as ex:
                        err = ex
                        time.sleep(.2)
                        continue
                    counter = 50
                    # Multiple checks for success to accommodate race condition in Windows
                    while counter and os.path.exists(file_path):
                        counter -= 1
                        time.sleep(.2)
                    if not counter:
                        err = RemoveFileError()
                        continue
                tries = 0
            if err:
                print(f"\nError removing the file: {file_path}")
                print(f"Error message: {err}\n")
                exit_with_code(1)
        else:
            print(f'\nUnable to remove (not a file): {file_path}\n')
            exit_with_code(1)


################################################################################

def run_command(command: str) -> None:
    """Executes a command in a subprocess.

    Args:
        command (str): Command to execute, including all command line parameters.
    """
    print(f'\nExecuting command: {command}\n')
    try:
        exit_code = subprocess.run(command, shell=True, check=True, capture_output=False, timeout=SPHINX_.BUILD_TIMEOUT).returncode
    except (SubprocessError, FileNotFoundError, OSError) as ex:
        print(f"ERROR executing process: {ex}")
        exit_code = 1
    if exit_code:
        exit_with_code(exit_code)


################################################################################

def do_build(target: str | None = None, language: str = '', clean: bool = False) -> None:
    """Perform the specified build operation.

    Args:
        target (str, optional): Type of build target to use. Defaults to None.
        language (str, optional): Language code to use for the build. If not specified, the default language is used.
        clean (bool, optional): Signals whether the build directory should be emptied before starting the build. Defaults to False.
    """
    if not (target and target in SPHINX_.BUILD_TARGETS):
        print(f"\nUnknown build target: {target}")
        exit_with_code(1)
    TagMapBuilder.build_all()
    print(f"\nBuilding target: {target}")
    if not (language and language in Languages.LANGUAGES):
        language = Languages.DEFAULT_LANGUAGE
    if language == Languages.DEFAULT_LANGUAGE:
        language_option = ''
    else:
        language_option = '-D language=' + language

    if clean:
        clean_dir = os.path.join(SPHINX_.BUILD_DIR, SPHINX_.BUILD_TARGETS[target]['dir'])
        print(f'\nCleaning build directory: {clean_dir}')
        clean_directory(clean_dir, target)

    command = (
        f"{SPHINX_.BUILD} -M {SPHINX_.BUILD_TARGETS[target]['cmd']} "
        f"{SPHINX_.SOURCE_DIR} {SPHINX_.BUILD_DIR} "
        f"{SPHINX_.BUILD_TARGETS[target]['extra']} {language_option}"
    ).strip().replace('  ', ' ')
    run_command(command)

    if target == 'pdf':
        # Additional PDF processing
        build_pdf(language=language)


################################################################################

def build_pdf(language: str = '') -> None:
    """Build post processing specific to PDF files.

    Keyword Arguments:
        language {str} -- Language to use for the build (default: {''})
    """
    save_dir = os.getcwd()
    os.chdir(os.path.join(SPHINX_.BUILD_DIR, 'latex'))
    build_pdf_command = f'lualatex {BASE_FILE_NAME}'
    print('\nBuilding PDF output - First Pass')
    run_command(build_pdf_command)
    make_index_command = f"makeindex -s python.ist {BASE_FILE_NAME}"
    print('\nBuilding PDF output - Building Index')
    run_command(make_index_command)
    print('\nBuilding PDF output - Second Pass')
    run_command(build_pdf_command)
    print(f"\nCompleted building {Languages.name(language)} language PDF output.")
    os.chdir(save_dir)


################################################################################

def build_pot() -> None:
    """Build the current 'gettext' language translation files and updates the *.po files for
    the supported languages.
    """
    command = ' '.join([SPHINX_.BUILD, '-b', 'gettext', SPHINX_.SOURCE_DIR, SPHINX_.LOCALE_DIR + '/gettext', '-c .'])
    print(f'Extracting POT files with command: {command}\n')
    exit_code = subprocess.run(command, shell=True, check=True, capture_output=False, timeout=SPHINX_.BUILD_TIMEOUT).returncode
    if exit_code:
        exit_with_code(exit_code)
    remove_generated_pot_files()


################################################################################

# Pages whose translations are generated by `generate_function_pages.py` from the translations
# of Picard. Their POT files are not wanted: Weblate must not see them, and the PO files
# must not be merged with them.
GENERATED_POT_PATTERN = os.path.join('functions', 'func_*.pot')


def remove_generated_pot_files() -> None:
    """Remove the POT files of the pages having generated translations (see GENERATED_POT_PATTERN)."""
    for pot_file in glob.glob(os.path.join(SPHINX_.GETTEXT_DIR, GENERATED_POT_PATTERN)):
        try:
            os.remove(pot_file)
        except OSError as ex:
            print(f'\nERROR removing the generated POT file {pot_file}: {ex}')
            exit_with_code(1)


################################################################################

class TagMapBuilder:
    """Builds the tag mapping files.
    """

    HTML_TEMPLATE = (
        '<!DOCTYPE html>\n'
        '<html lang="en">\n'
        '<head>\n'
        '  <title>MusicBrainz Picard Tag Mapping</title>\n'
        '  <meta charset="utf-8">\n'
        '  <meta name="keywords" content="MusicBrainz, Picard, Tags, Tag Map">\n'
        '  <meta name="description" content="Mapping of the metadata tags used with MusicBrainz Picard.">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
        '\n'
        '  <style>\n'
        '    body {\n'
        '      background-color: white;\n'
        '      color: black;\n'
        '      font-family: arial;\n'
        '      font-size: 11pt\n'
        '    }\n'
        '    table, th, td {\n'
        '      border: 1px solid black;\n'
        '      border-collapse: collapse;\n'
        '    }\n'
        '    th, td {\n'
        '      padding: 5px;\n'
        '      margin: 0;\n'
        '      text-align: left;\n'
        '    }\n'
        '    th, .column1 {\n'
        '      font-weight: bold;\n'
        '      background-color: #e6e6e6;\n'
        '    }\n'
        '    code {\n'
        '      background-color: lightgray;\n'
        '    }\n'
        '  </style>\n'
        '\n'
        '  <link rel="shortcut icon" href="https://picard-docs.musicbrainz.org/en/_static/picard-icon.png"/>\n'
        '</head>\n'
        '<body>\n'
        '  <h1>MusicBrainz Picard Tag Mapping</h1>\n'
        '{{table_info}}\n'
        '</body>\n'
        '</html>\n'
    )

    # --------------------------------------------------------------------------

    @staticmethod
    def _get_tag_notes(notes: int | list[int] | None) -> list[int]:
        """Provides the notes for the item.

        Args:
            notes (int | list[int] | None): The notes for the item.

        Returns:
            list[int]: List of the notes for the item.
        """
        if notes is None:
            return []
        if isinstance(notes, int):
            return [notes,]
        if isinstance(notes, list):
            return list(sorted(notes))
        return []

    # --------------------------------------------------------------------------

    @staticmethod
    def rc2cell(row: int, col: int) -> str:
        """Convert zero-based row and column to Excel cell identifier.

        Args:
            row (int): Row number (zero-based)
            col (int): Column number (zero-based)

        Returns:
            str: Excel cell identification string.
        """
        if col <= 0:
            cell_col = 'A'
        else:
            cell_col = ''
            col += 1
            while col > 0:
                col, temp = divmod(col, 26)
                if temp < 1:
                    temp = 26
                    col -= 1
                cell_col += chr(64 + temp)
            cell_col = cell_col[::-1]
        cell_row = int(max(row, 0)) + 1
        return f'{cell_col}{cell_row}'

    # --------------------------------------------------------------------------

    @classmethod
    def build_all(cls) -> None:
        """Build the tag mapping files.
        """
        cls.write_html()
        cls.write_spreadsheet()
        cls.write_rst()

    # --------------------------------------------------------------------------

    @classmethod
    def write_spreadsheet(cls) -> None:    # pylint: disable=too-many-locals
        """Output the tag mapping information in the form of an Excel spreadsheet (*.xlsx) file.
        """
        filename = os.path.join(conf.static_path, TAG_MAP_NAME + '.xlsx')
        print(f'Writing mapping spreadsheet file: {filename}')

        workbook = xlsxwriter.Workbook(filename)
        worksheet = workbook.add_worksheet()

        # Define formatting settings
        title_format = workbook.add_format({'bold': True, 'font_size': 30})
        tag_header_format = workbook.add_format({'bold': True, 'align': 'left', 'bg_color': '#e6e6e6', 'top': 6, 'bottom': 6, 'right': 1})
        tag_name_format = workbook.add_format({'bold': True, 'align': 'left', 'valign': 'top', 'bg_color': '#e6e6e6', 'bottom': 1})
        tag_info_format = workbook.add_format({'align': 'left', 'valign': 'top', 'text_wrap': True})
        notes_title_format = workbook.add_format({'bold': True, 'align': 'left', 'font_size': 18})
        # notes_number_format = workbook.add_format({'align': 'right', 'valign': 'top'})
        # notes_text_format = workbook.add_format({'align': 'left', 'valign': 'top'})

        # Write the title
        worksheet.write('A1', 'MusicBrainz Picard Tag Mapping', title_format)

        row = 2

        # Write the table headers
        for col, (name, val, pts, px) in enumerate(TAG_COLUMNS):    # pylint: disable=unused-variable
            worksheet.write(row, col, val, tag_header_format)
            worksheet.set_column(col, col, pts)

        # Write the tag values
        for tag in sorted(TAG_MAP, key=lambda x: x.tag_name.lower()):   # pylint: disable=too-many-nested-blocks
            row += 1
            for col, (name, val, pts, _px) in enumerate(TAG_COLUMNS):
                if col:
                    tag_maps = getattr(tag, name, None)
                    if tag_maps is None:
                        text = 'n/a'
                    else:
                        lines = []
                        if isinstance(tag_maps, TagMapInfo):
                            tag_maps = [tag_maps,]
                        for tag_map in tag_maps:
                            _id = tag_map.id.strip() or 'unknown'
                            _desc = re.sub(RE_FIND_URL, r'\1', tag_map.desc.replace('``', '')).strip()
                            if _desc:
                                _desc = f" {_desc}"
                            _notes = ' '.join(f"[{note}]" for note in cls._get_tag_notes(tag_map.notes))
                            lines.append(f"{_id}{_desc} {_notes}".strip())
                        text = '\n'.join(lines)
                    worksheet.write(row, col, text, tag_info_format)
                else:
                    text = getattr(tag, name, '').strip() or 'unknown'
                    for note in cls._get_tag_notes(tag.notes):
                        text += f" [{note}]"
                    worksheet.write(row, col, text, tag_name_format)

        # Freeze the table headers and first column
        worksheet.freeze_panes(3, 1, 3, 1)

        # Write the notes section
        row += 2
        worksheet.write(row, 1, 'Notes:', notes_title_format)
        for num in sorted(TAG_NOTES.keys()):
            row += 1
            text = str(TAG_NOTES[num]).replace('``', '')
            text = re.sub(RE_FIND_URL, r'\1', text)
            worksheet.write(row, 1, f'{num}.  {text}')

        workbook.close()

    # --------------------------------------------------------------------------

    @classmethod
    def write_html(cls) -> None:   # pylint: disable=too-many-locals, too-many-branches
        """Output the tag mapping information in the form of a stand-alone HTML file.
        """
        filename = os.path.join(conf.static_path, TAG_MAP_NAME + '.html')
        print(f'\nWriting HTML mapping file: {filename}')

        width = 0
        for (name, val, pts, px) in TAG_COLUMNS:    # pylint: disable=unused-variable
            width += px + 15
        html = f'<table width="{width}">\n<tr>\n'

        # Write the table headers
        for (name, val, pts, px) in TAG_COLUMNS:
            text = val.replace('\n', '<br />')
            html += f'  <th style="width: {px}px">{text}</th>\n'
        html += '</tr>\n'

        # Write the tag values
        for tag in sorted(TAG_MAP, key=lambda x: x.tag_name.lower()):   # pylint: disable=too-many-nested-blocks
            html += '<tr>\n'
            for col, (name, val, pts, px) in enumerate(TAG_COLUMNS):
                if col < 1:
                    text = getattr(tag, name, '').strip() or 'unknown'
                    link = tag.link.strip()
                    if link:
                        text = f'<a href="{link}">{text}</a>'
                    for note in cls._get_tag_notes(tag.notes):
                        text += f' <sup><a href="#fn{note}">[{note}]</a></sup>'
                else:
                    tag_maps = getattr(tag, name, None)
                    if tag_maps is None:
                        text = 'n/a'
                    else:
                        lines = []
                        if isinstance(tag_maps, TagMapInfo):
                            tag_maps = [tag_maps,]
                        for tag_map in tag_maps:
                            _id = tag_map.id
                            _desc = re.sub(RE_FIND_CODE, r'<code>\1</code>', tag_map.desc)
                            _desc = re.sub(RE_FIND_URL, r'<a href="\2">\1</a>', _desc).strip()
                            if _desc:
                                _desc = f" {_desc}"
                            _notes = ''
                            for note in cls._get_tag_notes(tag_map.notes):
                                _notes += f' <sup><a href="#fn{note}">[{note}]</a></sup>'
                            lines.append(f"<code>{_id}</code>{_desc}{_notes}")
                        text = '<br />'.join(lines)
                if col:
                    html += f'  <td>{text}</td>\n'
                else:
                    html += f'  <td class="column1">{text}</td>\n'
            html += '</tr>\n'
        html += '</table>\n\n'

        # Write the notes section
        html += '<h2>Notes:</h2>\n<ol>\n'
        for num in sorted(TAG_NOTES.keys()):
            text = TAG_NOTES[num].replace('\n', '<br />')
            text = re.sub(RE_FIND_CODE, r'<code>\1</code>', text)
            text = re.sub(RE_FIND_URL, r'<a href="\2">\1</a>', text)
            html += f'  <li style="width: 1200px;" id="fn{num}">{text}</li>\n'
        html += '</ol>\n'

        # Write the output file
        with open(filename, 'w', encoding='utf8') as ofile:
            ofile.write(cls.HTML_TEMPLATE.replace(r'{{table_info}}', html))

    # --------------------------------------------------------------------------

    @classmethod
    def write_rst(cls) -> None:    # pylint: disable=too-many-locals
        """Output the tag mapping information in the form of a restructured text (*.rst) file.
        """
        filename = os.path.join(SPHINX_.SOURCE_DIR, 'appendices', 'tag_mapping.rst')
        print(f'Writing RST mapping file: {filename}')

        rst = (
            '.. MusicBrainz Picard Documentation Project\n\n'
            '.. Picard Tag Mapping\n\n.. This file is automatically generated. Any changes entered manually will be overwritten.\n\n'
            '.. only:: html and not latex and not epub\n\n   .. |tag_map_html_link| raw:: html\n\n'
            '      <a href="../_static/MusicBrainz_Picard_Tag_Map.html" target="_blank">table</a>\n\n'
            '   .. |tag_map_xlsx_link| raw:: html\n\n'
            '      <a href="../_static/MusicBrainz_Picard_Tag_Map.xlsx" target="_blank">spreadsheet</a>\n\n'
            '.. |br| raw:: html\n\n   <br/>\n\n.. |nl| raw:: latex\n\n   \\newline\n\n'
        )

        temp = 'Appendix A: :index:`Tag Mapping <pair: mapping; tags>`'
        rst += temp + '\n' + '=' * len(temp) + '\n\n'
        rst += (
            'The following is a mapping between Picard internal tag names and those used by various tagging formats.\n\n'
            '.. only:: not latex and not epub\n\n'
            '   The mapping is also available as a |tag_map_html_link| or |tag_map_xlsx_link|.\n\n'
        )

        # Write the tag values
        for tag in sorted(TAG_MAP, key=lambda x: x.tag_name.lower()):   # pylint: disable=too-many-nested-blocks
            link = tag.link.strip()
            temp = tag.tag_name.replace('\n', ' ').strip()
            temp = f"`{temp} <{link}>`_" if link else temp
            for note in cls._get_tag_notes(tag.notes):
                temp += f" [#f{note}]_"
            temp = re.sub(r'\s+', ' ', temp).strip() + '\n'
            rst += temp + '-' * len(temp) + '\n.. csv-table::\n   :width: 100%\n   :widths: 37 100\n\n'
            for col, (name, val, _pts, _px) in enumerate(TAG_COLUMNS):
                if col:
                    tag_maps = getattr(tag, name, None)
                    if tag_maps is None:
                        temp = 'n/a'
                    else:
                        lines = []
                        if isinstance(tag_maps, TagMapInfo):
                            tag_maps = [tag_maps,]
                        for tag_map in tag_maps:
                            _id = tag_map.id
                            _desc = tag_map.desc.strip()
                            if _desc:
                                _desc = f" {_desc}"
                            _notes = ' '.join(f'[#f{note}]_' for note in cls._get_tag_notes(tag_map.notes))
                            lines.append(f"``{_id}``{_desc} {_notes}".strip())
                        temp = ' |br| |nl| '.join(lines)
                        temp = temp.replace('"', "'").strip()
                    rst += f'   "{val}", "{temp}"\n'
            seealso = tag.seealso.strip()
            if seealso:
                rst += '\n.. seealso::\n\n'
                for temp in seealso.split('\n'):
                    rst += ('   ' + temp).rstrip() + '\n'
            rst += '\n\n'

        # Write the notes
        rst += '.. rubric:: Notes:\n\n'
        for num in sorted(TAG_NOTES.keys()):
            note = TAG_NOTES[num].replace('\n', ' ').strip()
            rst += f".. [#f{num}] {note}\n"
        rst += '\n.. only:: latex\n\n   .. raw:: latex\n\n      \\clearpage\n'

        # Write the output file
        with open(filename, 'w', encoding='utf8') as ofile:
            ofile.write(rst)


################################################################################

def clean_mo() -> None:
    """Delete all compiled translation files (*.mo) from the gettext directory and subdirectories.
    """
    print('Deleting compiled translation *.mo files.')
    count = 0
    # get a recursive list of file paths including sub directories that matches pattern
    gettext_path = os.path.join(SPHINX_.LOCALE_DIR, '**', '*.mo')
    filelist = glob.glob(gettext_path, recursive=True)

    # Iterate over the list of filepaths and remove each file.
    for filepath in filelist:
        try:
            os.remove(filepath)
            count += 1
        except OSError as ex:
            print(f"Error deleting file: {filepath}\nException: {ex}")
            exit_with_code(1)
    print(f'Removed {count} files.')


################################################################################

def check_language(language: str, supported_only: bool = False) -> bool:
    """Checks that the specified language is a valid language code.

    Args:
        language (str): Language code to check.
        supported_only (bool, optional): Validates the specified language against the list of supported language codes only. Defaults to False.

    Returns:
        bool: True if the language code is valid, otherwise False.
    """
    if language and isinstance(language, str):
        if RE_TEST_LANGUAGE.match(language):
            if (not supported_only) or language in Languages.LANGUAGES:
                return True
    return False


################################################################################

def list_languages() -> None:
    """List the supported language options.
    """
    for lang_id in sorted(Languages.LANGUAGES):
        print(f'   {lang_id} - {Languages.name(lang_id)}')
    print("or 'all' to process all supported languages.\n")


################################################################################

def update_po(language: str, filegroup: str, filename: str) -> None:
    """Updates the specified po file.

    Args:
        language (str): Language to update
        filegroup (str): Topic group directory
        filename (str): File name (without extension) to update
    """
    print(f'{language}: {os.path.join(filegroup, filename)}', end='', flush=True)

    pot_file = os.path.join(SPHINX_.GETTEXT_DIR, filegroup, filename) + '.pot'
    po_file = os.path.join(SPHINX_.LOCALE_DIR, language, 'LC_MESSAGES', filegroup, filename) + '.po'
    if not os.path.exists(po_file):
        po_dir = os.path.split(po_file)[0]
        if not os.path.exists(po_dir):
            os.makedirs(po_dir)
        shutil.copyfile(pot_file, po_file)

    command = f"msgmerge --update --backup=none --lang={language} {po_file} {pot_file}"
    try:
        results = subprocess.run(command, shell=True, check=True, capture_output=True, timeout=SPHINX_.BUILD_TIMEOUT)
        exit_code = results.returncode
        if results.stdout.strip():
            print(f"{results.stdout.decode('utf-8').strip()}")
        if results.stderr.strip():
            print(f"{results.stderr.decode('utf-8').strip()}")
    except (SubprocessError, FileNotFoundError, OSError) as ex:
        print(f"\nERROR executing process: {ex}")
        exit_code = 1
    if exit_code:
        exit_with_code(exit_code)


################################################################################

def update_po_files_for_language(language: str) -> None:
    """Update the po files for the specified language.

    Args:
        language (str): Language code to update
    """
    lang_title = Languages.name(language)
    print(f"\n\nUpdating the {lang_title} ({language}) files.\n")

    # Check if `msgmerge` is available
    command = "msgmerge --version"
    try:
        use_msgmerge = not subprocess.run(command, shell=True, check=True, capture_output=True, timeout=SPHINX_.BUILD_TIMEOUT).returncode
    except (SubprocessError, FileNotFoundError, OSError):
        use_msgmerge = False

    if use_msgmerge:
        # `msgmerge` is available so use it as the preferred po file updater
        for dirpath, _dirnames, filenames in os.walk(SPHINX_.GETTEXT_DIR):
            filegroup = '' if dirpath == SPHINX_.GETTEXT_DIR else dirpath.split(os.path.sep)[-1]
            for filename in filenames:
                if not filename.endswith('.pot'):
                    continue
                fileroot = filename[:-4]
                update_po(language, filegroup, fileroot)

    else:
        # `msgmerge` is not available so use the fallback `sphinx-intl` po file updater
        command = ' '.join([SPHINX_.INTL, 'update', '-p', SPHINX_.GETTEXT_DIR, '-l', language])
        exit_code = subprocess.run(command, shell=True, timeout=SPHINX_.BUILD_TIMEOUT, check=True).returncode
        if exit_code:
            exit_with_code(exit_code)


################################################################################

def build_all_po_files() -> None:
    """Helper function to build all language po files.
    """
    print('\nUpdating PO files for other languages.')
    for language in sorted(Languages.LANGUAGES):
        if language == Languages.DEFAULT_LANGUAGE:
            continue
        update_po_files_for_language(language)


################################################################################

def get_stdout_from_command(command: str) -> str:
    """Run the specified command in a shell and return the stdout response as a string.

    Args:
        command (str): Command to run

    Returns:
        str: stdout response for the command output
    """
    print(f"Running command: {command}")
    response = subprocess.run(
        command,
        shell=True,
        check=True,
        capture_output=True,
        encoding='utf8',
        timeout=COMMAND_TIMEOUT,
    )
    return response.stdout


################################################################################

def is_in_locale_dir(fullpath: str) -> bool:
    """Checks if the specified filepath is in a locale directory.

    Args:
        fullpath (str): Full path and name of file to check

    Returns:
        bool: True if the file is in a locale directory otherwise false.
    """
    for locale_dir in LOCALE_DIRS:
        if fullpath.startswith(locale_dir):
            return True
    return False


################################################################################

class GitStaging:
    """Class to provide git file staging functions.
    """
    # pylint: disable=too-few-public-methods

    RE_GIT_STAT_LINE = re.compile(r"\s*(\S+)\s+(.*)$")

    RE_CHANGED_TRANSLATION_LINE = re.compile(r'[+-](msgid|msgstr)\s?"')
    RE_CHANGED_STRINGS_LINE = re.compile(r'[+-]"')
    RE_CHANGED_LOCATION_LINE = re.compile(r'[+-]#: \.\./')
    RE_CHANGED_FUZZY_LINE = re.compile(r'[+-]#, fuzzy', re.IGNORECASE)

    RE_IGNORE_COMMENT_LINE = re.compile(r'[+-]#')
    RE_IGNORE_LINE_STARTS = re.compile(r'^( |@|--- |diff|index)')
    RE_IGNORE_HEADER_LINES_1 = re.compile(r'[+-].*\\n"$')
    RE_IGNORE_HEADER_LINES_2 = re.compile(r'[+-]"(' + HEADER_KEYS_TO_IGNORE + r')', re.IGNORECASE)

    def __init__(self):
        """Initialize the GitStaging class.
        """
        self.stage_rst = False
        self.files_to_stage: dict[str, str] = {}
        self.files_to_ignore: set[str] = set()
        self.tx_strings: dict[str, set[str]] = {}

    # --------------------------------------------------------------------------

    def stage_files_for_git(self, save_files: bool = False, stage_rst: bool = False, dryrun: bool = False) -> bool:
        """Stage translation files, and optionally translation template and restructured text files, for git.

        Args:
            save_files (bool, optional): Save the git status and git diff output to files. Defaults to False.
            stage_rst (bool, optional): Optionally stage changed restructured text files. Defaults to False.
            dryrun (bool, optional): Dry run only - do not stage any files. Defaults to False.

        Returns:
            bool: True on success or False on error during processing.
        """
        print("\nStaging changed files for git.\n")
        self.files_to_ignore: set[str] = set()
        self.files_to_stage = {}
        self.stage_rst = stage_rst

        try:
            command = 'git status --porcelain'
            git_stat = get_stdout_from_command(command)
            if save_files:
                with open(STATUS_FILE, 'w', encoding='utf-8') as f:
                    f.write(git_stat)
            git_stat = git_stat.splitlines()

            command = 'git diff --ignore-cr-at-eol'
            git_diff = get_stdout_from_command(command)
            if save_files:
                with open(DIFF_FILE, 'w', encoding='utf-8') as f:
                    f.write(git_diff)
            git_diff = git_diff.splitlines()

        except subprocess.SubprocessError as ex:
            print(f"\nError running:{command}\nException: {ex}")
            return False

        print("Getting the list of translation files.")
        print(" - Parsing the git status output")
        self._parse_git_status(git_stat)

        print(" - Parsing the git diff output.")
        self._parse_git_diff(git_diff)

        if self.files_to_stage:
            print("\nFiles to add to git staging:")
            for filename, action in self.files_to_stage.items():
                print(f' + "{filename}" [{action}]')
                if not dryrun:
                    if subprocess.run(
                            f'git add "{filename}"',
                            shell=True,
                            check=False,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            timeout=COMMAND_TIMEOUT
                            ).returncode:
                        print(f"\nThere was a problem adding {filename} to the commit.\n")
                        return False
            if dryrun:
                print("\nNo files staged due to dry run option enabled.")
        else:
            print("\nNo files to stage for git.")
        return True

    # --------------------------------------------------------------------------

    def _parse_git_status(self, git_stat: list[str]) -> None:
        """Parse the git status response to add new or deleted files.

        Args:
            git_stat (list): List of lines in the git status response
        """
        stage_types = FILE_TYPES
        if self.stage_rst:
            stage_types.add('.rst')
        for line in git_stat:
            matches = self.RE_GIT_STAT_LINE.match(line)
            if not matches:
                continue
            status = matches.group(1)
            fullfilename = matches.group(2)
            filename = os.path.split(fullfilename)[1]
            ext = os.path.splitext(filename)[1]
            if '_video_thumbnail' in fullfilename:
                self.files_to_ignore.add(fullfilename)
            elif status == "??" and fullfilename not in self.files_to_ignore and \
                    is_in_locale_dir(fullfilename) and fullfilename.endswith('/'):
                self.files_to_stage[fullfilename] = 'Added'
            elif ext not in stage_types:
                self.files_to_ignore.add(fullfilename)
            elif status == "D":
                self.files_to_stage[fullfilename] = 'Deleted'
            elif status == "??" and fullfilename not in self.files_to_ignore:
                self.files_to_stage[fullfilename] = 'Added'
            elif status == "M" and fullfilename not in self.files_to_ignore and \
                    self.stage_rst and ext == '.rst':
                self.files_to_stage[fullfilename] = 'Modified'

    # --------------------------------------------------------------------------

    def _parse_git_diff(self, git_diff: list[str]) -> None:
        """Parse the git diff response.  Do not add translation files that only have changed
        comment lines or minor changes to headers.

        Args:
            git_diff (list): List of lines in the git diff response.
        """
        # pylint: disable=too-many-branches
        # pylint: disable=too-many-statements

        fullfilename = ''
        filename = ''
        self.tx_strings = {}
        for text in TRANSLATION_KEY_GROUPS:
            self.tx_strings[f"+{text}"] = set()
            self.tx_strings[f"-{text}"] = set()

        line_count = len(git_diff)
        line_num = 0
        while line_num < line_count:
            line: str = git_diff[line_num]
            line_num += 1

            # Ignore selected line starts
            if not line or self.RE_IGNORE_LINE_STARTS.match(line):
                continue

            line = line.strip()

            # Ignore blank lines
            if not line:
                continue

            # Ignore changed comment lines
            if self.RE_IGNORE_COMMENT_LINE.match(line):
                continue

            # Ignore changed header lines
            if self.RE_IGNORE_HEADER_LINES_1.match(line) or self.RE_IGNORE_HEADER_LINES_2.match(line):
                # Keep skipping lines until header line ends with '\n"'
                while line_num < line_count and not self.RE_IGNORE_HEADER_LINES_1.match(line.strip()):
                    line = git_diff[line_num]
                    line_num += 1
                continue

            # Start a new file filename for processing
            if line.startswith("+++ "):
                if filename:
                    self._do_process(filename, fullfilename)
                fullfilename = line[6:].strip()
                filename = os.path.split(fullfilename)[-1]

                # Ignore non-translation files
                if os.path.splitext(filename)[1] not in FILE_TYPES or not is_in_locale_dir(fullfilename):
                    fullfilename = filename = ''
                    continue

                # Ignore files already processed
                if fullfilename in self.files_to_stage or fullfilename in self.files_to_ignore:
                    fullfilename = filename = ''
                    continue

            if not filename:
                continue

            # Check for changed translation 'msgid' or 'msgstr' strings.
            match = self.RE_CHANGED_TRANSLATION_LINE.match(line)
            if match:
                action = line[0]
                key = f"{action}{match.group(1)}"
                text = line[len(match.group(0)):-1]

                # Append to text from continuation lines.
                while line_num < line_count and str(git_diff[line_num]).strip() and str(git_diff[line_num]).startswith(f'{action}"'):
                    text += str(git_diff[line_num]).strip()[2:-1]
                    line_num += 1

                self.tx_strings[key].add(text)

                continue

            # Check for changed translation strings not starting with 'msgid' or 'msgstr'.
            # Note that changed sections of lines show removals before additions.
            match = self.RE_CHANGED_STRINGS_LINE.match(line)
            if match:
                minus = plus = ''
                action = line[0]
                text = line[len(match.group(0)):-1]

                # Append to text from continuation lines.
                while line_num < line_count and str(git_diff[line_num]).strip() and str(git_diff[line_num]).startswith(f'{action}"'):
                    text += str(git_diff[line_num]).strip()[2:-1]
                    line_num += 1

                if action == '-':
                    minus = text
                    text = ''
                    action = '+'
                    while line_num < line_count and str(git_diff[line_num]).strip() and str(git_diff[line_num]).startswith(f'{action}"'):
                        text += str(git_diff[line_num]).strip()[2:-1]
                        line_num += 1
                    plus = text

                if plus != minus:
                    self.files_to_stage[fullfilename] = 'Modified'
                    self._reset_tx_strings()
                    filename = fullfilename = ''

                minus = plus = ''

                continue

            # Check for changed location comment lines
            if self.RE_CHANGED_LOCATION_LINE.match(line):
                action = line[0]
                text = line.rsplit(':', maxsplit=1)[-1].strip()

                key = f"{action}location"
                self.tx_strings[key].add(text)

                continue

            # Add changed fuzzy comment lines
            if self.RE_CHANGED_FUZZY_LINE.match(line):
                self.files_to_stage[fullfilename] = 'Modified'
                self._reset_tx_strings()
                filename = fullfilename = ''

        # Handle any outstanding changes at the end of the git diff output
        self._do_process(filename, fullfilename)

    # --------------------------------------------------------------------------

    def _check_tx_strings_differences(self) -> bool:
        """Checks for mismatches between translation 'msgid' and 'msgstr'
        values added and removed from a file.

        Returns:
            bool: True if there is a mismatch, otherwise False.
        """
        for key in TRANSLATION_KEY_GROUPS:
            s_p: set[str] = self.tx_strings[f"+{key}"]
            s_m: set[str] = self.tx_strings[f"-{key}"]
            if s_p.difference(s_m) or s_m.difference(s_p):
                return True
        return False

    # --------------------------------------------------------------------------

    def _reset_tx_strings(self) -> None:
        """Reset the translation strings dictionary.
        """
        for key in self.tx_strings:
            self.tx_strings[key] = set()

    # --------------------------------------------------------------------------

    def _do_process(self, filename: str, fullfilename: str) -> None:
        """Process the translation strings for the file and add the file to the
        proper group (stage or ignore).

        Args:
            filename (str): Name of the file.
            fullfilename (str): Full path and name of the file.
        """
        if filename and fullfilename not in self.files_to_stage and fullfilename not in self.files_to_ignore:

            if self._check_tx_strings_differences():
                self.files_to_stage[fullfilename] = 'Modified'
            else:
                self.files_to_ignore.add(fullfilename)

        self._reset_tx_strings()
        filename = fullfilename = ''


##############################################################################

class LanguageStatus:   # pylint: disable=too-few-public-methods
    """Class to determine the status of a language translation.
    """

    class InvalidLocaleError(Exception):
        """Exception raised when an invalid locale code is provided.
        """
        def __init__(self, message='Invalid Locale Error'):
            self.message = message
            super().__init__(self.message)

    class MissingLocaleError(Exception):
        """Exception raised when a locale code files are missing.
        """
        def __init__(self, message='Missing Locale Error'):
            self.message = message
            super().__init__(self.message)

    # --------------------------------------------------------------------------

    def __init__(self, locale: str) -> None:
        """Initialize a LanguageStatus instance.

        Args:
            locale (str): Locale to process

        Raises:
            self.InvalidLocaleError: Invalid locale exception
            self.MissingLocaleError: Missing locale files exception
        """
        self.language = locale
        if not check_language(locale):
            raise self.InvalidLocaleError(f"Invalid locale code: {locale}")

        self.filepath = os.path.join(SPHINX_.LOCALE_DIR, locale)
        if not os.path.isdir(self.filepath):
            raise self.MissingLocaleError(f"Locale files not found for: {locale}")

    # --------------------------------------------------------------------------

    def _get_po_files(self) -> list[str]:
        """Get a list of the PO files in the specified file path (recursively).

        Returns:
            list[str]: List of PO files in the file path.
        """

        cut_length = len(self.filepath) + 1

        paths = []
        for dirpath, _dirnames, filenames in os.walk(self.filepath):
            for filename in filenames:
                if filename.endswith('.po') and '/.' not in dirpath:
                    paths.append(os.path.join(dirpath, filename)[cut_length:])

        return sorted(paths)

    # --------------------------------------------------------------------------

    def _get_translations(self, filepath: str) -> tuple[int, int]:
        """Process translation *.po file to extract information.

        Args:
            filepath (str): PO file to process.

        Returns:
            tuple[int, int]: Total translation strings, Number of translated strings.
        """

        RE_GET_STRING = re.compile(r'^[^"]*"(.*)"$')

        total = 0
        translated = 0
        with open(filepath, 'r', encoding='utf8') as f:
            lines = f.readlines()

        flagid = False
        flagstr = False
        flagheader = True
        msgid = ""
        msgstr = ""

        for line in lines:
            line = line.strip()
            if not line:
                if msgid:
                    total += 1
                    if msgstr.strip():
                        translated += 1
                msgid = ""
                msgstr = ""
                flagheader = False
                flagid = False
                flagstr = False
                continue

            if flagheader:
                continue

            if line.startswith('#~'):
                # Beginning of suggestions section.
                break

            if line.startswith('#:') or line.startswith('#, fuzzy'):
                # ('#:') Translation reference.
                # ('#, fuzzy') Indicates a "fuzzy" translation, which is not counted as translated.
                continue

            if line.startswith('msgid '):
                # Beginning of a new translation entry.
                flagid = True
                flagstr = False

            if line.startswith('msgstr '):
                # Beginning of a translation value.
                flagid = False
                flagstr = True

            matches = RE_GET_STRING.match(line)
            if not matches:
                continue

            text = matches.group(1)
            if flagid:
                msgid += text

            if flagstr:
                msgstr += text

        return total, translated

    # --------------------------------------------------------------------------

    def get_status(self) -> tuple[int, int, int]:
        """Get the status of the language translation.

        Returns:
            tuple[int, int, int]: Number of files, Total translation strings, Number of translated strings.
        """
        count = 0
        total = 0
        translated = 0
        for po_file in self._get_po_files():
            count += 1
            file_path = os.path.join(self.filepath, po_file)
            file_total, file_translated = self._get_translations(file_path)
            total += file_total
            translated += file_translated
        return count, total, translated


################################################################################

def main_process_status(args: argparse.Namespace) -> None:
    """Process the status action.

    Args:
        args (argparse.Namespace): Command line arguments from argparse
    """
    if 'all' in [x.lower().strip() for x in args.status_locale]:
        process_locales = sorted(Languages.LANGUAGES)
        process_locales.remove(Languages.DEFAULT_LANGUAGE)
    else:
        process_locales = [x.strip() for x in args.status_locale if x.strip()]

    if not process_locales:
        print("\nNo locale specified for status check.\n")
        exit_with_code(1)

    summary = []
    max_locale_length = 0
    error_code = 0

    for process_locale in sorted(process_locales):
        print(f"Processing locale: '{process_locale}' - {Languages.name(process_locale)}")
        try:
            processor = LanguageStatus(process_locale)
        except (LanguageStatus.InvalidLocaleError, LanguageStatus.MissingLocaleError) as ex:
            print(f"{ex.message}\n")
            error_code += 1
            continue

        try:
            count, total, translated = processor.get_status()
        except Exception as ex:     # pylint: disable=broad-exception-caught
            print(f"Error occurred while processing locale '{process_locale}': {ex}\n")
            error_code += 1
            continue

        percent = 0.0
        if total > 0:
            percent = (translated / total) * 100.0
        else:
            print(f"No translation strings found for '{process_locale}' - {Languages.name(process_locale)}\n")
            error_code += 1
            continue

        print(f"Reviewed {count:,} translation PO files")
        print(f"Status: {translated:,} of {total:,} strings translated ({percent:.1f}%)\n")

        text = f" '{process_locale}' - {Languages.name(process_locale)}"
        max_locale_length = max(max_locale_length, len(text))

        summary.append((f" '{process_locale}' - {Languages.name(process_locale)}", percent))

    if len(summary) > 1:
        print("\nSummary of translation status:")
        for line in summary:
            print(f"{line[0]:<{max_locale_length}} : {line[1]:>5.1f}% translated")

    exit_with_code(error_code)


################################################################################

def main_process_git_stage(args: argparse.Namespace) -> None:
    """Process the git stage action.

    Args:
        args (argparse.Namespace): Command line arguments from argparse
    """
    save_files = args.save_files if 'save_files' in vars(args) else False
    processor = GitStaging()
    exit_with_code(0 if processor.stage_files_for_git(
        save_files=save_files,
        stage_rst=args.stage_rst,
        dryrun=args.dryrun,
    ) else 1)


################################################################################

def main_process_info_type(args: argparse.Namespace) -> None:
    """Process the info type action.

    Args:
        args (argparse.Namespace): Command line arguments from argparse
    """
    if args.info_type == 'about':
        print(ABOUT_TEXT)
        exit_with_code(0)

    elif args.info_type == 'warranty':
        print(WARRANTY_TEXT)
        exit_with_code(0)

    elif args.info_type == 'languages':
        print('\nSupported languages are:')
        list_languages()
        exit_with_code(0)

    else:
        print(f"\nUnknown info type: '{args.info_type}'\n")
        exit_with_code(1)


################################################################################

def main_process_build_targets(process_languages: list[str], args: argparse.Namespace) -> None:
    """Process the build targets action.

    Args:
        process_languages (list): languages to process
        args (argparse.Namespace): Command line arguments from argparse
    """
    for target in args.build_targets:
        if target in SPHINX_.BUILD_TARGETS:
            for lang in process_languages:
                do_build(target=target, language=lang, clean=True)

        elif target == 'contributors':
            build_acknowledgements_file()

        elif target == 'map':
            TagMapBuilder.build_all()

        elif target == 'po':
            build_all_po_files()

        elif target == 'pot':
            build_pot()
            build_all_po_files()

        elif target == 'all':
            TagMapBuilder.build_all()
            build_pot()
            clean_mo()
            build_all_po_files()
            for build_target in SPHINX_.BUILD_TARGETS:
                for lang in process_languages:
                    do_build(target=build_target, language=lang, clean=True)

        else:
            print(f"\nUnknown build target: '{args.build_target}'\n")
            exit_with_code(1)

    exit_with_code(0)


################################################################################

def main_process_clean_targets(args: argparse.Namespace) -> None:
    """Process the clean targets action.

    Args:
        args (argparse.Namespace): Command line arguments from argparse
    """
    for target in args.clean_targets:

        if target in {'build', 'html', 'pdf'}:
            clean_directory(SPHINX_.BUILD_DIR, 'build')

        elif target == 'mo':
            clean_mo()

        elif target == 'all':
            clean_mo()
            clean_directory(SPHINX_.BUILD_DIR, 'build')

        else:
            print(f"\nUnknown clean target: '{target}'\n")
            exit_with_code(1)

    exit_with_code(0)


################################################################################

def main_process_test_targets(process_languages: list[str], args: argparse.Namespace) -> None:
    """Process the test targets action.

    Args:
        process_languages (list): languages to process
        args (argparse.Namespace): Command line arguments from argparse
    """
    # pylint: disable=too-many-branches

    verbose = args.test_verbose if 'test_verbose' in vars(args) else False
    ignore_warnings = args.test_ignore_warnings if 'test_ignore_warnings' in vars(args) else False

    for target in args.test_targets:
        if target == 'rst':
            run_lint(SPHINX_.SOURCE_DIR, verbose=verbose, fail_on_warnings=not ignore_warnings)

        elif target == 'sphinx':
            for lang in process_languages:
                run_sphinx_test(language=lang)

        elif target == 'po':
            checker = POCheck()
            if process_languages == [Languages.DEFAULT_LANGUAGE]:
                checker.check(SPHINX_.LOCALE_DIR)
            else:
                for lang in process_languages:
                    test_target = os.path.join(SPHINX_.LOCALE_DIR, lang)
                    checker.check(test_target)

        elif target == 'fuzzy':
            checker = POCheck()
            if process_languages == [Languages.DEFAULT_LANGUAGE]:
                checker.check(SPHINX_.LOCALE_DIR, fuzzy=True)
            else:
                for lang in process_languages:
                    test_target = os.path.join(SPHINX_.LOCALE_DIR, lang)
                    checker.check(test_target, fuzzy=True)

        elif target == 'python':
            run_isort()
            run_flake8()
            run_pylint()

        elif target == 'isort':
            run_isort()

        elif target == 'flake8':
            run_flake8()

        elif target == 'pylint':
            run_pylint()

        elif target == 'html':
            print('\nThat function is still under development.\n')
            exit_with_code(1)

        elif target == 'pdf':
            print('\nThat function is still under development.\n')
            exit_with_code(1)

        else:
            print(f"\nUnknown test target: '{target}'\n")
            exit_with_code(1)

    exit_with_code(0)


################################################################################

def get_process_languages(args) -> list[str]:
    """Get the list of languages to process.

    Args:
        args (argparse.Namespace): Command line arguments from argparse

    Returns:
        list[str]: List of languages to process
    """
    if 'language' in vars(args):

        if args.language == 'all':
            return sorted(Languages.LANGUAGES)

        if check_language(args.language):
            return [args.language]

        print(f'\nInvalid language selected: {args.language}')
        if not ('build_target' in vars(args) and (args.build_target == 'po')):
            print('\nPlease select from:')
            list_languages()

        exit_with_code(1)

    return [Languages.DEFAULT_LANGUAGE]


################################################################################

RE_NAME_1 = re.compile(r'\(.*\)')       # Text enclosed within ()
RE_NAME_2 = re.compile(r'\[.*\]')       # Text enclosed within []
RE_NAME_3 = re.compile(r'\s[js]r\.?$')  # Jr. and Sr. (periods optional)
RE_NAME_4 = re.compile(r'\si*v?i*$')    # Generation (ex. II, IV, V or VI)


def _make_sort_name(name_to_process: str) -> str:
    """Build the sort key for a contributor name.

    Args:
        name_to_process (str): Contributor name to process.

    Returns:
        str: Sort key for the contributor name.
    """
    extra: list[str] = []

    for regex in (RE_NAME_1, RE_NAME_2):
        while True:
            _match = regex.search(name_to_process)
            if not _match:
                break
            extra.append(_match.group())
            name_to_process = regex.sub('', name_to_process).strip()

    while True:
        _match = RE_NAME_3.search(name_to_process)
        if _match:
            extra.insert(0, _match.group().strip())
            name_to_process = RE_NAME_3.sub('', name_to_process).strip()
            continue
        _match = RE_NAME_4.search(name_to_process)
        if not _match:
            break
        extra.insert(0, _match.group().strip())
        name_to_process = RE_NAME_4.sub('', name_to_process).strip()

    parts = name_to_process.strip().split()

    if len(parts) > 1:
        parts[0], parts[-1] = parts[-1], parts[0]
    elif parts and parts[0] == 'anonymous':
        parts.insert(0, '0')
    parts.extend(extra)
    return ' '.join(parts)


################################################################################

def _build_contributors_table(names: list[str]) -> str:
    """Build the three-column RST list-table for the contributors list.

    Args:
        names (list): Lines read from the contributors list.

    Returns:
        str: RST list-table containing the sorted contributors.
    """
    names_dict: dict[str, str] = {}
    for name in names:
        name = name.strip()
        if not name or name.startswith('#'):
            continue
        name = name.split(' #', 1)[0].strip()
        names_dict[_make_sort_name(name.lower())] = name

    table = ".. list-table::\n   :header-rows: 0\n   :widths: 1 1 1\n\n"
    count = 0
    for _key, name in sorted(names_dict.items()):
        table += f"   {' ' if count else '*'}  -  {name}\n"
        count = (count + 1) % 3
    table += "      -\n" * ((3 - count) % 3)
    return table


################################################################################

def build_acknowledgements_file() -> None:
    """Generate the acknowledgements page from the template and contributors list.
    """
    ack_root = os.path.join('about_picard', 'acknowledgements')
    ack_template = ack_root + '_template.txt'
    ack_rst = ack_root + '.rst'

    try:
        with open(ack_template, 'r', encoding='utf8') as f:
            text = f.read()
    except OSError:
        print("ERROR: There was an error reading the acknowledgements page template.")
        return

    try:
        with open('contributors.txt', 'r', encoding='utf8') as f:
            names = f.readlines()
    except OSError:
        print("ERROR: There was an error reading the contributors list.")
        return

    try:
        with open(ack_rst, 'w', encoding='utf8') as f:
            f.write(text.replace('{contributors}', _build_contributors_table(names)))
    except OSError:
        print("ERROR: There was an error writing the acknowledgements page file.")


################################################################################

def main() -> None:
    """Main part of script to execute.
    """

    args = parse_command_line()

    # print(f"\nargs: {args}\n")
    # sys.exit(0)

    if 'status_locale' in vars(args):
        main_process_status(args)

    if 'git_stage' in vars(args):
        main_process_git_stage(args)

    process_languages = get_process_languages(args)

    if 'info_type' in vars(args):
        main_process_info_type(args)

    elif 'build_targets' in vars(args):
        main_process_build_targets(process_languages, args)

    elif 'clean_targets' in vars(args):
        main_process_clean_targets(args)

    elif 'test_targets' in vars(args):
        main_process_test_targets(process_languages, args)

    else:
        # show help information
        show_help()

    exit_with_code(0)


##############################################################################


if __name__ == '__main__':
    main()
