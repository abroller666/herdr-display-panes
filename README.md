# herdr-display-panes

[![release](https://img.shields.io/github/v/release/abroller666/herdr-display-panes)](https://github.com/abroller666/herdr-display-panes/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![herdr plugin](https://img.shields.io/badge/herdr-plugin-8ec07c)](https://herdr.dev/plugins/)

[日本語](README.ja.md)

tmux's `display-panes` for [Herdr](https://herdr.dev).

![herdr-display-panes demo](assets/demo.gif)

Press one key to open a popup with a map of the panes in the current tab.
Each pane gets a one-key label, top-left first: the home row
(`a` `s` `d` `f` `g` `h` `j` `k` `l`), then the top row (`w` … `p`) and the
bottom row (`z` … `m`), up to 25 panes. Press a label to focus that pane.

```
┌──────────────────────────────┐
│              a               │
│            claude            │
│      fix-login-redirect      │
└──────────────────────────────┘
┌──────────────┐┌──────────────┐
│      s       ││      d       │
│    codex     ││  ~/project   │
└──────────────┘└──────────────┘
Press a key to jump / q or Esc to close
```

- **Keycap badges**: each pane's key is shown on a colored badge. Agent panes
  are colored, shell panes are gray. The key is drawn in dark or light text,
  whichever reads better on the badge color, so dark custom colors work too.
  Badges shrink to fit small panes and stay the same size across the map.
- **Current pane stands out**: a tinted background, a heavy border and a `●`
  in its title; the other panes are dimmed.
- **Pane IDs and titles**: a pane's ID (like `w1:p2`) and, when set, its
  title (its Herdr label) are shown on its top border, as `w1:p2 · title`.
  Narrow panes cut or drop the title, then shorten the ID to `p2`; very small
  ones show only the key. Emoji are simplified (`⚠️` as `⚠`, no skin tones).
- **Small popups**: if the panes do not all fit on the map, a plain list of
  keys and panes is shown instead.
- **Agent info**: agent panes show the agent name and session title; shell
  panes show the working directory.
- **Your colors**: pick one color for all agents, or a color per agent
  (see [Configuration](#configuration)). Neutral colors follow your terminal's
  background and foreground, so light and dark themes both work.
- **Plain text**: no graphics protocol needed, so it works in any terminal.
- The popup closes on `q`, `Esc`, or after 10 seconds.

## Requirements

- Herdr 0.9.2 or newer
- macOS or Linux (tested on macOS)
- `python3` (3.8+, standard library only)

## Install

```sh
herdr plugin install abroller666/herdr-display-panes
```

To pin a release, pass `--ref`:

```sh
herdr plugin install abroller666/herdr-display-panes --ref v0.2.12
```

Add a keybinding to `~/.config/herdr/config.toml`:

```toml
[[keys.command]]
key = "prefix+i"
type = "plugin_action"
command = "abroller666.display-panes.open"
description = "display panes"
```

Then reload: `herdr server reload-config`.

## Configuration

Optional. Create `config.json` in the plugin config directory
(`herdr plugin config-dir abroller666.display-panes`):

```json
{
  "labels": "asdfghjklwertyuiopzxcvbnm",
  "timeout": 10,
  "agent_color": "#9ece6a",
  "agent_colors": {
    "claude": "#d97757",
    "codex": "#7aa2f7",
    "devin": "#ffffff"
  },
  "shell_color": "#ffffff"
}
```

- `labels`: keys assigned to panes, top-left to bottom-right. Duplicates and
  `q` are ignored. At most `len(labels)` panes get a label;
  the rest are drawn without a key. Only printable
  ASCII characters without spaces (`!` … `~`) are supported; if `labels`
  contains anything else (e.g. non-ASCII or spaces), a warning is printed and
  the default labels are used. Either case of a letter works, unless both are
  in `labels`; `q` always closes the popup.
- `timeout`: seconds before the popup closes by itself.
- `agent_color`: border and badge color for agent panes (`#rrggbb` or `#rgb`).
  Defaults to green.
- `agent_colors`: per-agent overrides keyed by agent name (case-insensitive).
  Agents not listed use `agent_color`.
- `shell_color`: border and badge color for the focused shell pane (a pane
  with no agent running). Defaults to the terminal's foreground color (white
  on dark themes). Unfocused shell panes stay gray.

## License

MIT
