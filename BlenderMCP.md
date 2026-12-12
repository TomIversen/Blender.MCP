Help me set up MCP for Blender (https://github.com/ahujasid/mcp-for-blender) so you can control Blender. It has two parts, and both are needed:
- The MCP server: the `mcp-for-blender` Python package, which my AI app launches.
- The Blender addon: runs inside Blender and listens on port 9876.

If you can run commands on my computer, do the steps yourself. If you can't, walk me through them one at a time and ask me to paste back each output.

1. Check what's already there. Don't change anything yet.
- My OS, and whether Blender 3.0 or newer is installed.
- uv: run `uvx --version`. If it isn't on PATH, also look in ~/.local/bin (and /opt/homebrew/bin on macOS).
- Server: whether my MCP client config already has a server that runs `mcp-for-blender`. If it runs the old `blender-mcp` package, it needs switching to `mcp-for-blender`. For Claude Code run `claude mcp list`, for Codex `codex mcp list`; for Claude Desktop, Cursor, VS Code and OpenCode, read their MCP config file.
- Addon: whether `blender_mcp.py` or a `blender_mcp` folder is in Blender's addons folder:
  macOS: ~/Library/Application Support/Blender/<version>/scripts/addons
  Windows: %APPDATA%\Blender Foundation\Blender\<version>\scripts\addons
  Linux: ~/.config/blender/<version>/scripts/addons
  With uv, `uvx mcp-for-blender addon-paths` lists these folders and any existing install.
Tell me what you found and what's missing.

2. If uv is missing, recommend installing it with its official installer (not `pip install uv`):
- macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows: `winget install --id=astral-sh.uv -e`
Then open a new terminal so `uvx` is on PATH. If I'd rather not install uv, use step 3b.

3a. With uv, install only what's missing:
- Both missing: run `uvx mcp-for-blender setup --dry-run` and show me what it would change, then run `uvx mcp-for-blender setup --yes`. It configures every MCP client it finds, then installs and enables the addon.
- Only the server missing: the same two commands, each with `--skip-addon` added.
- Only the addon missing: `uvx mcp-for-blender install-addon`
- Both already there: `uvx mcp-for-blender@latest update` brings both up to date.
setup gives GUI apps the full path to uvx, because they don't inherit the terminal's PATH. If you edit a config by hand, do the same: "command" is the output of `which uvx` (Windows: `where uvx`) and "args" is ["mcp-for-blender"].

3b. Without uv, use pipx:
- Run `pipx install mcp-for-blender`, then `pipx ensurepath`.
- Server: setup needs uv, so edit my MCP client config yourself. Back the file up, keep the other servers, and add a `blender` server whose "command" is the full path from `which mcp-for-blender` (Windows: `where mcp-for-blender`), with no args.
- Addon, if missing: `mcp-for-blender install-addon`
- On Windows, Smart App Control blocks that launcher (OS error 4551). Use Python from python.org instead: `py -m pip install mcp-for-blender`, then `py -m blender_mcp install-addon`, and set the server to "command": "py", "args": ["-m", "blender_mcp"].

4. Finish:
- The addon is only enabled automatically if Blender was closed during setup. Otherwise, in Blender go to Edit > Preferences > Add-ons, search "MCP for Blender" and tick it.
- Fully quit and reopen my AI app (Cmd+Q on macOS, quit from the system tray on Windows) so it starts the server.
- Open Blender, press N in the 3D viewport, open the MCP for Blender tab and check its server is running.
- Connect only one AI app to Blender at a time.

If something fails, see https://www.mcp-for-blender.com/docs/installation