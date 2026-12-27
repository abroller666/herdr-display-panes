# herdr-display-panes

[![release](https://img.shields.io/github/v/release/abroller666/herdr-display-panes)](https://github.com/abroller666/herdr-display-panes/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![herdr plugin](https://img.shields.io/badge/herdr-plugin-8ec07c)](https://herdr.dev/plugins/)

[English](README.md)

[Herdr](https://herdr.dev) で tmux の `display-panes` を使えるようにするプラグインです。

![herdr-display-panes のデモ](assets/demo.ja.gif)

キーを押すと、現在のタブのペイン配置図がポップアップで表示されます。
各ペインには左上から順に1文字のキーが割り当てられ、そのキーを押すとペインに移動します。
ホームポジションの段 (`a` `s` `d` `f` `g` `h` `j` `k` `l`)、上の段 (`w` … `p`)、
下の段 (`z` … `m`) の順で、最大 25 ペインまで対応します。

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

- **キーキャップ風のバッジ**: 各ペインのキーを色付きのバッジで表示します。
  エージェントのペインは色付き、シェルのペインはグレーです。キーの文字は
  バッジの色に合わせて濃い色か明るい色の読みやすい方になるので、暗い色を
  設定しても読めます。小さいペインではバッジも小さくなり、配置図全体で
  大きさがそろいます。
- **現在のペインが目立つ**: カーソルのあるペインは薄く色の付いた背景・太線の枠・
  見出しの `●` で表示し、ほかのペインは暗く表示します。
- **ペインの ID とタイトル**: ペインの ID (`w1:p2` など) を枠の上辺に表示します。
  タイトル (Herdr のラベル) が設定されていれば、`w1:p2 · タイトル` のように続けて表示します。
  幅の狭いペインではタイトルを省略し、それでも入らなければ ID を `p2` のように短縮します。
  ごく小さいペインではキーだけを表示します。絵文字は簡略化します (`⚠️` は `⚠`、肌の色は省略)。
- **小さい画面にも対応**: 配置図に全ペインが収まらないときは、キーとペインの一覧に切り替えます。
- **エージェントの情報**: エージェントのペインにはエージェント名とセッション名、
  シェルのペインには作業ディレクトリを表示します。
- **配色は自分で決められる**: 全エージェント共通の色、またはエージェントごとの色を
  設定できます ([設定](#設定) を参照)。そのほかの色はターミナルの背景色・文字色に
  合わせるので、ライト/ダークどちらのテーマでも使えます。
- **テキストのみで描画**: 画像プロトコルを使わないので、どのターミナルでも動きます。
- `q`、`Esc`、または 10 秒経過でポップアップが閉じます。

## 必要なもの

- Herdr 0.9.2 以降
- macOS または Linux (動作確認は macOS)
- `python3` (3.8 以降、標準ライブラリのみ)

## インストール

```sh
herdr plugin install abroller666/herdr-display-panes
```

リリースを固定する場合は `--ref` を指定します:

```sh
herdr plugin install abroller666/herdr-display-panes --ref v0.2.13
```

`~/.config/herdr/config.toml` にキーバインドを追加します:

```toml
[[keys.command]]
key = "prefix+i"
type = "plugin_action"
command = "abroller666.display-panes.open"
description = "display panes"
```

`herdr server reload-config` で反映します。

## 設定

任意です。プラグインの設定ディレクトリ
(`herdr plugin config-dir abroller666.display-panes`) に `config.json` を置きます:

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

- `labels`: ペインに割り当てるキー (左上から右下の順)。重複と `q` は無視されます。
  ラベルが付くのは最大 `labels` の文字数分のペインで、残りはキーなしで表示します。使用できるのは空白を除く
  印字可能なASCII文字 (`!` … `~`) のみです。それ以外 (非ASCII文字や空白など) を
  含む場合は警告を表示し、デフォルトのラベルを使います。英字は大文字・小文字の
  どちらでも選べます (両方を `labels` に入れた場合は区別します)。`q` は常に閉じるキーです。
- `timeout`: ポップアップが自動で閉じるまでの秒数。
- `agent_color`: エージェントのペインの枠とバッジの色 (`#rrggbb` または `#rgb`)。
  省略時は緑です。
- `agent_colors`: エージェントごとの色 (エージェント名で指定、大文字小文字は区別しない)。
  書いていないエージェントは `agent_color` の色になります。
- `shell_color`: カーソルのあるシェルのペイン (エージェントを起動していないペイン) の
  枠とバッジの色。省略時はターミナルの文字色 (暗いテーマでは白) です。
  カーソルのないシェルのペインはグレーのままです。

## ライセンス

MIT
