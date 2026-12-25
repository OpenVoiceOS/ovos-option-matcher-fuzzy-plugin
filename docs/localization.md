# Localization
<!-- agent-hint
covers: the languages, the words for "last", the language lookup and how to change the words
source: ovos_option_matcher_fuzzy/locale/, ovos_option_matcher_fuzzy/__init__.py, locale/
generated: no
verify: python3 docs/check_examples.py
see: how-it-works.md
-->

This page lists the languages of the plugin and shows how to change their words.

The plugin has one word file for each language, `last.voc`, with the words for "last".
numtag reads the positions, so a wrong number reading is corrected in [numtag](https://github.com/TigreGotico/numtag).

## Languages

| Tag | Language | Entries in `last.voc` |
|-----|----------|-----------------------|
| `pt-PT` | Portuguese (Portugal) | `final`, `último` |
| `pt-BR` | Portuguese (Brazil) | `final`, `último` |
| `es-CO` | Spanish (Colombia) | no file, reads `es-ES` |
| `fr-FR` | French | `dernier`, `dernière`, `final`, `finale` |
| `it-IT` | Italian | `ultimo`, `ultima`, `finale` |
| `de-DE` | German | `letzte`, `letzten`, `letzter`, `letztes`, `letztem`, `abschließend`, `ende` |
| `nl-NL` | Dutch | `laatste`, `laatst`, `finale` |
| `da-DK` | Danish | `sidst`, `endelig` |
| `kab` | Kabyle | not supported |
| `hi-IN` | Hindi | not supported |
| `bn-IN` | Bengali | not supported |
| `mwr` | Marwari | not supported |
| `ca-ES` | Catalan | `final`, `acaba` |
| `cs-CZ` | Czech | `poslední` |
| `en-US` | English | `final`, `last`, `latest` |
| `es-ES` | Spanish | `final`, `último` |
| `eu-ES` | Basque | `azken` |
| `gl-ES` | Galician | `derradeiro`, `último` |
| `pl-PL` | Polish | `ostatni`, `ostatnim`, `końcówka` |
| `sv-SE` | Swedish | `sista`, `senaste` |

For a language that is not supported, only the similarity stage works.
An answer that this stage does not match raises `ValueError`, so `ask_selection` returns `None` ([issue 16](https://github.com/OpenVoiceOS/ovos-option-matcher-fuzzy-plugin/issues/16)).

## Lookup

The plugin standardizes the language tag.
If a folder has that tag, the plugin reads it.
If not, `ovos_spec_tools.language.closest_lang` picks the closest folder.
A tag with no region counts as its default region: `pt` reads `pt-PT`.
If no folder is close enough, the lookup raises `ValueError`.

The plugin keeps the words of a language in memory after the first read.

## Change the words

The plugin reads `ovos_option_matcher_fuzzy/locale/<tag>/last.voc`.
The folder `locale/` at the root of the repository holds a copy, which the package does not include.
[OVOS Localize](https://openvoiceos.github.io/ovos-localize/) reads the root copy.
A change in the root copy has no effect on the plugin, so make the same change in the two files.

Rules for the file:

- Write one word or phrase on each line.
- The plugin removes the spaces around a line and ignores blank lines.
- The match ignores case, but it keeps accents. Write each word as speech-to-text writes it.
- Do not change the file name.
- An entry matches inside longer words, so do not add a short entry that is part of a common word.

## Add a language

1. Make `ovos_option_matcher_fuzzy/locale/<tag>/last.voc`, with a tag such as `da-DK`.
2. Put the same file in `locale/<tag>/`.
3. Make sure that numtag reads numbers in the language.
4. Add the language to the table on this page.
5. Run the tests and `python3 docs/check_examples.py`.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](integration.md)
