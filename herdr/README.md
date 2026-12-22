# Shared Herdr configuration

This folder contains the shared settings an agent can apply when asked to sync
Herdr on a machine.

- [Desktop settings](desktop/settings.json)
- [Desktop layout choices](desktop/layout.json)
- [Desktop shortcuts](desktop/keys.json)
- [TUI configuration](tui/config.toml)

## Sync with an agent

Point the agent at this folder and ask it to pull the latest configuration and
apply the relevant settings locally.

For an existing checkout:

```sh
git pull --ff-only
```

The agent should then:

1. Read the installed Herdr documentation and inspect the current configuration.
2. Back up affected local files.
3. Apply shared desktop settings and appropriate shortcuts while preserving
   unrelated settings, machine-specific paths, and platform keyboard behavior.
4. Use Herdr's supported commands for layout choices; do not hand-edit app-owned
   layout state or shipped layouts.
5. For the TUI, apply the shared theme while preserving unrelated local options,
   validate with `herdr config check`, and reload the TUI when needed.
6. Check for configuration errors and verify the result locally.

Sync is performed only when requested. There are no sync scripts, background
jobs, or scheduled tasks. Local desktop files and machine details must not be
uploaded to this repository.
