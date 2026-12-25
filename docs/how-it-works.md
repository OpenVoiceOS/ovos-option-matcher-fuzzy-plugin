# How it works
<!-- agent-hint
covers: the three matching stages of match_option, their order and their limits
source: ovos_option_matcher_fuzzy/__init__.py, test/test_fuzzy_option_matcher.py
generated: no
verify: python3 docs/check_examples.py
see: localization.md, configuration.md
-->

This page shows how `match_option(utterance, options, lang)` picks an option.
Read it to learn why an answer gives a certain result.

The method runs three stages in order.
The first stage that finds an option returns it.
When `lang` is not given, the method uses `en-US`.

```mermaid
flowchart TD
    A[utterance] --> B{similarity of the best option is min_conf or more?}
    B -- yes --> C[return that option]
    B -- no --> D{utterance contains a last.voc entry?}
    D -- yes --> E[return the last option]
    D -- no --> F{numtag finds a position from 1 to the option count?}
    F -- yes --> G[return the option at that position]
    F -- no --> H[return None]
```

`options` must hold at least one entry.

## Stage 1: similarity

The plugin calls `match_one` from `ovos_utils.parse` with its default strategy.
That strategy is the ratio of `difflib.SequenceMatcher`, from 0 to 1.
The plugin returns the option with the highest ratio when the ratio is `min_conf` or more.
The default `min_conf` is `0.65`.

The comparison is case-sensitive and works on characters.
It does not use the language, and it does not know synonyms.
This stage runs first, so a similar option wins over a position in the same answer.

## Stage 2: words for "last"

The plugin reads `last.voc` for the language.
If the lowercase utterance contains one of the entries, the plugin returns the last option.

The test is a substring test.
A word that contains an entry also matches: "finally" contains "final".
An answer that means "second to last" also picks the last option ([issue 13](https://github.com/OpenVoiceOS/ovos-option-matcher-fuzzy-plugin/issues/13)).

A language without a `last.voc` file within reach raises `ValueError` at this stage.
Stage 3 does not run then ([issue 16](https://github.com/OpenVoiceOS/ovos-option-matcher-fuzzy-plugin/issues/16)).
See [Localization](localization.md).

## Stage 3: position

The plugin calls `numtag.tag_numbers(utterance, lang)`.
The call returns the numbers in the utterance, in reading order.
The plugin takes the first number that meets all these conditions:

- It is an ordinal or a cardinal number.
- It is a whole number from 1 to the number of options.
- numtag does not mark it as an article. In "uma guitarra", "uma" names no position.

A number that is out of range picks nothing.
In "uma guitarra, a segunda opção", the article is skipped and "segunda" picks the second option.

```python
from ovos_option_matcher_fuzzy import FuzzyOptionMatcherPlugin

matcher = FuzzyOptionMatcherPlugin()
options = [f"item {i}" for i in range(1, 21)]

matcher.match_option("number seventeen", options, lang="en-US")     # "item 17"
matcher.match_option("o número dezassete", options, lang="pt-PT")   # "item 17"
matcher.match_option("nummer siebzehn", options, lang="de-DE")      # "item 17"
```

With ten options, "number seventeen" gives `None`:

```python
options = [f"item {i}" for i in range(1, 11)]

matcher.match_option("number seventeen", options, lang="en-US")     # None
matcher.match_option("option 7", options, lang="en-US")             # "item 7"
```

---
[Home](index.md) · [Next →](configuration.md)
