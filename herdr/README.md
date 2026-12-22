# My Herdr setup

I use [Herdr desktop](https://herdr.dev/app/docs/) on Windows and [Herdr TUI](https://herdr.dev/tui/docs/configuration/) in WSL. This folder keeps my settings for each one in Git.

| Client | My setup | Files |
| --- | --- | --- |
| Windows desktop | Main layout at 120% zoom, Paper in light mode and Graphite in dark mode, JetBrains Mono and Geist | [Settings](desktop/settings.json) · [Sidebar and panel widths](desktop/layout.json) · [Shortcuts](desktop/keys.json) |
| WSL terminal | Dracula in both light and dark mode | [Config](tui/config.toml) |

## Set up a new machine

Install Git and Python 3.11 or newer. Each client needs Python in the environment where it runs. Open Herdr desktop first so it can receive layout commands.

From PowerShell in a folder on your Windows drive, run the following commands. Skip the last line if you only use the desktop app.

```powershell
git clone https://github.com/mdwiltfong/mdwiltfong.git
cd mdwiltfong
py -3 herdr/sync.py desktop
wsl.exe --exec python3 herdr/sync.py tui
```

For a terminal-only install, clone the same repo inside WSL and run `python3 herdr/sync.py tui` from its root. For an open TUI, press **Ctrl+B**, then **Shift+R** to reload. [Named sessions share the same config](https://herdr.dev/tui/docs/persistence-remote/).

Add `--dry-run` to either installer command to preview file changes.

## Keep machines in sync

Edit the files linked above and commit the changes. On each other machine, run `git pull --ff-only` from the repo root and repeat the installer commands for the clients you use. Sync is manual. The installer runs locally and never uploads changes made in the app.

## What changes locally

- Desktop merges settings and shortcuts into `~/.config/herdr-app` under your Windows user profile. Matching keys take the values here. Other shortcuts, WSL preferences and worktree paths stay local. The script uses Herdr's commands to select Main, apply both themes and size the sidebar and side panel.
- TUI validates the result with `herdr config check`. It installs the full config on a fresh setup. For an existing file it updates the theme name and automatic switching, keeping other options and custom color overrides. The default path is `~/.config/herdr/config.toml` inside WSL.
- The script respects `HERDR_APP_HOME`, `HERDR_CONFIG_PATH` and `XDG_CONFIG_HOME`. Before replacing a preferences file it saves a sibling `.bak-…` copy and prints its path. To undo a file change, copy the backup over the original. Restore previous layout choices in the app.

Sessions, terminals, workspace names, connections, logs and Herdr's generated files stay on each machine.
