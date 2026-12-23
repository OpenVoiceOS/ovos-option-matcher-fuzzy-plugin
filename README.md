# ovos-option-matcher-fuzzy-plugin
<!-- agent-hint
covers: what the plugin does, the install command, the configuration keys, one Python example
source: ovos_option_matcher_fuzzy/__init__.py, pyproject.toml, test/
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://openvoiceos.org) plugin reads the answer to a multiple-choice question.
It takes what the user said and returns one of the options that a skill offered, or `None`.
A user can say the option, its position, or a word that means "last".

## Install

```bash
uv pip install --prerelease=allow ovos-option-matcher-fuzzy-plugin
```

Install a prerelease, because the stable release does not read positions with [numtag](https://github.com/TigreGotico/numtag).
If the stable release is installed, add `-U` to the command.
Run the command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.

A skill calls the plugin through `OVOSSkill.ask_selection`.
This method loads option matcher plugins in `ovos-workshop` 8.2.0a1 and later releases, and those releases depend on this plugin.

## Configuration

`ask_selection` uses this plugin when no other plugin is set.
This `mycroft.conf` block names it explicitly:

```json
{
  "skills": {
    "ask_selection_plugin": "ovos-option-matcher-fuzzy-plugin"
  }
}
```

| Key | Where | Default | Effect |
|-----|-------|---------|--------|
| `skills.ask_selection_plugin` | `mycroft.conf` | `ovos-option-matcher-fuzzy-plugin` | the option matcher for all skills |
| `ask_selection_plugin` | `settings.json` of a skill | not set | the option matcher for that skill |
| `min_conf` | `config` argument of the class | `0.65` | the lowest similarity that the first stage accepts |

The plugin does not read `mycroft.conf` for `min_conf`.
`ask_selection` sets it from its own `min_conf` argument.

## Example

```python
from ovos_option_matcher_fuzzy import FuzzyOptionMatcherPlugin

matcher = FuzzyOptionMatcherPlugin()
options = ["play jazz music", "play rock music", "play classical music"]

matcher.match_option("jazz music", options)                    # "play jazz music"
matcher.match_option("the second one", options, lang="en-US")  # "play rock music"
matcher.match_option("the last option", options)               # "play classical music"
matcher.match_option("xyzzy frobnicator quux", options)        # None
```

The plugin has words for "last" in [15 languages](docs/localization.md), and numtag reads the positions.
For example, German "die zweite option" picks the second option.

When no option is similar enough, a word for "last" anywhere in the answer picks the last option, also inside a longer word.
For this reason, "second to last" picks the last option ([issue 13](https://github.com/OpenVoiceOS/ovos-option-matcher-fuzzy-plugin/issues/13)).

## Documentation

| Page | What you get there |
|------|--------------------|
| [Documentation index](docs/index.md) | all pages of this repository, in reading order |
| [How it works](docs/how-it-works.md) | the three matching stages and their limits |
| [Configuration](docs/configuration.md) | the threshold and the plugin selection |
| [Localization](docs/localization.md) | the languages and how to change the words |
| [Integration](docs/integration.md) | use from a skill or from Python, and how to write another matcher |
| [OVOS technical manual: agent plugins](https://openvoiceos.github.io/beta-technical-manual/agent-plugins/) | where option matchers fit among the agent plugins |

## License

[Apache 2.0](LICENSE).
