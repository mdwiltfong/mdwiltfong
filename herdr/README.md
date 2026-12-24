# Shared Herdr configuration

On macOS and Windows, the [personal desktop layout](desktop/layouts/michael-close-spaces.json)
adds a [close button](desktop/mods/michael-spaces-close/main.js) to each space
and uses the same [Files panel](desktop/mods/michael-files-softwrap/main.js).

Open a `.md` or `.markdown` file in **Files** to see the rendered **Preview**.
Choose **Source** to see the Markdown with line numbers and soft wrapping.
Both views are read-only. Other text files still open in the soft-wrapped editor.

- [Desktop settings](desktop/settings.json)
- [Desktop layout and widths](desktop/layout.json)
- [Desktop shortcuts](desktop/keys.json)
- [TUI configuration](tui/config.toml)

## Sync with an agent

Ask the agent to pull the latest configuration from `main` and apply it locally.
For an existing checkout on `main`, run `git pull --ff-only`.

Read the installed Herdr documentation, inspect the current configuration,
and back up affected files. Preserve unrelated settings, machine-specific paths
and platform keyboard shortcuts.

### Desktop

If `michael-close-spaces` is already active and you only want the Markdown
toggle, back up the installed `mods/michael-files-softwrap/main.js` and replace
it with [the shared file](desktop/mods/michael-files-softwrap/main.js).
Run `herdr-app check` on the installed mod folder and skip to step 5.
The toggle uses the same file on macOS and Windows and needs no new shortcuts.

For a full setup, follow these steps.

1. Open Herdr and apply the shared settings and appropriate shortcuts.
2. Copy both complete folders from [desktop/mods](desktop/mods) into the
   desktop app's `mods/` directory, including the SVG icons and `mod.json` files.
   Run `herdr-app check <mod-folder>` on each installed folder before switching.
3. Copy [michael-close-spaces.json](desktop/layouts/michael-close-spaces.json)
   into the app's `layouts/` directory. Leave shipped layouts and app-owned
   state files untouched.
4. Use the values in [desktop/layout.json](desktop/layout.json) to select
   the custom layout and set the widths. The current commands are

   ```sh
   herdr-app do layout.switch --name michael-close-spaces
   herdr-app do layout.show --id sidebar
   herdr-app do layout.resize --id sidebar --px 178
   herdr-app do layout.resize --id panel --px 608
   ```

5. Check `herdr-app status` for the active layout and errors. Verify that
   each space has an **×** button. Open this README in **Files** and check
   that **Preview** shows formatted headings. Switch to **Source**, narrow
   the panel to check wrapping, then switch back to **Preview**.
   To return to the built-in layout, run
   `herdr-app do layout.switch --name main`.

### TUI

Apply the shared theme while preserving unrelated local options. Validate with
`herdr config check` and reload the TUI when needed.

Sync is performed only when requested. There are no sync scripts, background
jobs, or scheduled tasks. Local desktop files and machine details must not be
uploaded to this repository.
