# Configuration
<!-- agent-hint
covers: the min_conf key, the constructor config and the keys that select an option matcher
source: ovos_option_matcher_fuzzy/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: how-it-works.md, integration.md
-->

This page lists the settings of the plugin and the keys that select it.

## Plugin key

| Key | Type | Default | Effect |
|-----|------|---------|--------|
| `min_conf` | number | `0.65` | stage 1 returns an option when its similarity is this value or more |

The plugin reads this key from the `config` argument of the class:

```python
from ovos_option_matcher_fuzzy import FuzzyOptionMatcherPlugin

matcher = FuzzyOptionMatcherPlugin(config={"min_conf": 0.85})
```

A skill does not set it in this way.
`OVOSSkill.ask_selection` creates the plugin with no config, then writes its own `min_conf` argument to it.
The default of that argument is also `0.65`.
To change the threshold in a skill, pass the argument:

```python
choice = self.ask_selection(options, dialog="which_one", min_conf=0.85)
```

A `min_conf` entry in `mycroft.conf` or in `settings.json` has no effect.

## Values

| Value | Effect on stage 1 |
|-------|-------------------|
| `0` | it returns the most similar option for each answer, so stages 2 and 3 never run |
| a higher value | it accepts less, and more answers go to stages 2 and 3 |
| `1` | it accepts only an answer that is equal to an option, with the same case |

`min_conf` has no effect on stages 2 and 3.

## Select the plugin

The entry point name is `ovos-option-matcher-fuzzy-plugin`, in the group `opm.agents.option_matcher`.
`ask_selection` takes the first of these values that is set:

1. `ask_selection_plugin` in the `settings.json` of the skill.
2. `skills.ask_selection_plugin` in `mycroft.conf`.
3. `ovos-option-matcher-fuzzy-plugin`.

For all skills:

```json
{
  "skills": {
    "ask_selection_plugin": "ovos-option-matcher-fuzzy-plugin"
  }
}
```

For one skill, in its `settings.json`:

```json
{
  "ask_selection_plugin": "ovos-option-matcher-fuzzy-plugin"
}
```

If the named plugin does not load, `ask_selection` logs an error and uses this plugin.

## Language

`match_option` takes the language from its `lang` argument, and uses `en-US` without one.
It does not read a `lang` key from its config.
`ask_selection` passes the language of the skill.

---
[← Prev](how-it-works.md) · [Home](index.md) · [Next →](localization.md)
