.. MusicBrainz Picard Documentation Project

.. _func_title_lang:

$title_lang
===========

| Usage: **$title_lang(text[,lang1,lang2,...])**
| Category: text
| Implemented: Picard 3.1

**Description:**

Returns ``text`` converted to title case using language-specific rules for minor words.

Language arguments can be ISO 639-3 codes (such as ``eng``, ``fra``, ``deu``), locale codes (such as ``fr``, ``de_DE``), or special keywords:

- ``_metadata``: languages from ``%language%`` and ``%_releaselanguage%``
- ``_auto``: the user interface language (or system locale if unset)
- ``_all``: all defined languages (if ``_all`` appears anywhere in the list, all defined languages are used)

If no languages are given, ``_metadata`` is used, falling back to English (``eng``) if no supported language is found. If explicit languages are given and none are supported, no minor-word lowercase rules are applied (matching ``$title()``).

For all supported Latin-script languages, words are kept lowercase only between the first and last words of a title or major punctuation segment (``:``, ``?``, ``!``, ``—``, ``：``, ``？``, ``！``). Unicase scripts (such as Japanese and Chinese) are left unchanged. Quoted segments and part-of-speech distinctions (such as prepositions used as adverbs like "Plug In Baby") are not detected automatically. Elided articles with an apostrophe (such as French ``l'amour`` or Italian ``dell'amore``) are treated as a single word and are not split or lowercased mid-title.

.. note::

   The built-in minor-word lists are best-effort. Matching also checks unaccented forms for accented minor words (to support ASCII-converted tags), which increases the risk of false matches across languages when using ``_all`` or combining multiple languages.


**Examples:**

The following statements will return the values indicated:

.. code-block:: taggerscript

   $title_lang(the lord of the rings,eng)     ==>  "The Lord of the Rings"
   $title_lang(le seigneur des anneaux,fra)   ==>  "Le Seigneur des Anneaux"
   $title_lang(live: the best of it,eng)      ==>  "Live: The Best of It"
   $title_lang(voyage a paris,fra)            ==>  "Voyage a Paris"
