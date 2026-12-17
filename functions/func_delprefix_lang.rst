.. MusicBrainz Picard Documentation Project

.. _func_delprefix_lang:

$delprefix_lang
===============

| Usage: **$delprefix_lang(text[,lang1,lang2,...])**
| Category: text
| Implemented: Picard 3.1

**Description:**

Deletes language-specific leading prefixes (such as articles) from the beginning of ``text``. Matching is case-sensitive and supports apostrophe prefixes (such as French ``L'`` and ``L’``) when followed by optional whitespace and a word character. Leading and trailing whitespace is removed from ``text``.

Language arguments can be ISO 639-3 codes (such as ``eng``, ``fra``, ``deu``), locale codes (such as ``fr``, ``de_DE``), or special keywords:

- ``_metadata``: languages from ``%language%`` and ``%_releaselanguage%``
- ``_auto``: the user interface language (or system locale if unset)
- ``_all``: all defined languages (if ``_all`` appears anywhere in the list, all defined languages are used)

If no languages are given, ``_metadata`` is used, falling back to English (``eng``) if no supported language is found. If explicit languages are given and none are supported, no prefixes are matched.

.. warning::

   Using ``_all`` can cause false matches when a prefix in one language is an ordinary word in another (for example, German "Die" or Italian "I" in English titles). The built-in language prefix tables are best-effort.


**Examples:**

The following statements will return the values indicated:

.. code-block:: taggerscript

   $delprefix_lang(Le Monde,fra)         ==>  "Monde"
   $delprefix_lang(L’Étranger,fra)       ==>  "Étranger"
   $delprefix_lang(Der Spiegel,_all)     ==>  "Spiegel"
   $delprefix_lang(An Example,eng)       ==>  "Example"
