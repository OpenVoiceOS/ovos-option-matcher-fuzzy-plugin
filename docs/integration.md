# Integration
<!-- agent-hint
covers: use from a skill, from Python and through OPM, and how to write another option matcher
source: ovos_option_matcher_fuzzy/__init__.py, pyproject.toml, test/
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page shows how a skill or a Python program uses the plugin.

## From a skill

A skill calls `ask_selection` and does not import the plugin.

```python
from ovos_workshop.skills.ovos import OVOSSkill


class MySkill(OVOSSkill):
    def handle_intent(self, message):
        choice = self.ask_selection(["pizza", "pasta", "salad"],
                                    dialog="what would you like")
        if choice is None:
            self.speak_dialog("did_not_understand")
            return
        self.speak_dialog("you_chose", {"choice": choice})
```

`ask_selection` speaks the options, asks the question and waits for the answer.
Then it calls `match_option` with the answer, the options and the language of the skill.

| Situation | Result of `ask_selection` |
|-----------|---------------------------|
| the list of options is empty | `None`, with no question |
| the list has one option | that option, with no question |
| the user gives no answer | `None` |
| no stage matches the answer | `None` |
| the matcher raises an error | `None`, and the error goes to the log |

## From Python

```python
from ovos_option_matcher_fuzzy import FuzzyOptionMatcherPlugin

matcher = FuzzyOptionMatcherPlugin()
options = ["alpha", "beta", "gamma", "delta", "epsilon"]

matcher.match_option("the first one", options, lang="en-US")      # "alpha"
matcher.match_option("third", options, lang="en-US")              # "gamma"
matcher.match_option("two", options, lang="en-US")                # "beta"
matcher.match_option("final", options)                            # "epsilon"
matcher.match_option("die zweite option", options, lang="de-DE")  # "beta"
matcher.match_option("el primero", options, lang="es-ES")         # "alpha"
matcher.match_option("troisième", options, lang="fr-FR")          # "gamma"
```

`match_option` returns one of the entries of `options`, or `None`.
It raises `ValueError` for a language with no `last.voc` file within reach, when stage 1 does not match ([issue 16](https://github.com/OpenVoiceOS/ovos-option-matcher-fuzzy-plugin/issues/16)).

## Through OVOS Plugin Manager

```python
from ovos_plugin_manager.agents import load_option_matcher_plugin

cls = load_option_matcher_plugin("ovos-option-matcher-fuzzy-plugin")
matcher = cls(config={"min_conf": 0.7})
```

## Another option matcher

To match in a different way, make a subclass of `OptionMatcherEngine` and implement `match_option`.

```python
from typing import List, Optional

from ovos_plugin_manager.templates.agents import OptionMatcherEngine


class MyOptionMatcher(OptionMatcherEngine):
    def match_option(self, utterance: str, options: List[str],
                     lang: Optional[str] = None) -> Optional[str]:
        return utterance if utterance in options else None
```

Register the class in the `opm.agents.option_matcher` group:

```toml
[project.entry-points."opm.agents.option_matcher"]
my-option-matcher-plugin = "my_plugin:MyOptionMatcher"
```

Then set `ask_selection_plugin` to `my-option-matcher-plugin`, as [Configuration](configuration.md) shows.

---
[← Prev](localization.md) · [Home](index.md)
