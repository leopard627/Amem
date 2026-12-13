# See what Amem saved and retrieved

[한국어](ACTIVITY.ko.md) · [Back to Amem](../README.md)

The preview offers event messages in Codex and Claude Code, plus an optional terminal status line. Pick one mode. The status display makes no API calls. Actual saves and searches use your configured service.

| Setting | What you see |
| --- | --- |
| Unset | No activity feedback or activity files |
| `AMEM_ACTIVITY=messages` | A receipt after each supported event. The host may style it as a warning. No status file. |
| `AMEM_ACTIVITY=statusline` | Latest event in the current session, with local time. Requires a renderer below. |

## Prepare the plugin

Use the repository checkout for this preview. Prior ZIPs do not contain `amem-activity`. On macOS or Linux, run the following from the repository root in a dedicated shell. The approved directory must already exist.

~~~sh
export AMEM_KIT="$PWD"
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
python examples/activity.py
export AMEM_ACTIVITY=messages
export AMEM_ACTIVITY_LANG=en
export AMEM_CAPTURE_ROOT=/absolute/path/to/approved-project
~~~

Load your editor from the same shell. The plugin can display results from an existing Amem MCP connection without capture consent. To add search, follow [the MCP setup guide](https://alprouter.com/en/docs/amem-agent-plugins) and name the server `amem`. The read tools are `search_memory` and `read_memory`.

**Optional automatic capture** sends eligible user messages and final replies to Amem. Review [data flow](#data-flow) first. Supply `ALPROUTER_API_KEY` and `AMEM_USER_ID` through a trusted launcher, then set `AMEM_WRITE_CONSENT=1` only for a consenting user. Remove the variable and restart the editor to stop capture. The key and subject should match your MCP connection if the two are meant to share memory.

## Codex

~~~sh
codex plugin marketplace add leopard627/Amem
codex plugin add amem@alprouter
cd "$AMEM_CAPTURE_ROOT"
codex
~~~

For a local checkout, use `codex plugin marketplace add "$AMEM_KIT"` in the first step instead. Review the executable paths and approve the intended hooks in `/hooks`. Check the MCP connection in `/mcp`. If a marketplace named `alprouter` is already registered, check its path and version before installing. These hook commands must resolve to the preview environment.

### Optional Codex CLI footer

Set `AMEM_ACTIVITY=statusline` in the shell before launch. Add a separate entry to your existing Codex configuration, using the absolute path to your installed command.

~~~toml
[mcp_servers.amem_activity]
command = "/absolute/path/to/Amem/.venv/bin/amem-activity"
args = ["codex"]
env = { AMEM_ACTIVITY = "statusline", AMEM_ACTIVITY_LANG = "en" }
~~~

In supported CLI versions, enable **Custom status line** in `/experimental` and restart the CLI. Choose Amem under `/statusline`. This experimental provider renders the Amem badge and last event, replacing the selected CLI footer. To undo, select the previous provider and remove only the entry above. Desktop clients may only expose hook events.

## Claude Code

With the Python commands on your PATH, choose one installation method. To install from GitHub, run the following.

~~~sh
claude plugin marketplace add leopard627/Amem
claude plugin install amem@alprouter
cd "$AMEM_CAPTURE_ROOT"
claude
~~~

For a single session from your local checkout, skip installation and use this command.

~~~sh
cd "$AMEM_CAPTURE_ROOT"
claude --plugin-dir "$AMEM_KIT/editors/claude-code"
~~~

Check the hooks in `/hooks` and the search connection in `/mcp`. An editor launched outside this shell may not have the Python commands on its path.

### Optional Claude Code status line

Set `AMEM_ACTIVITY=statusline` before launching Claude Code. If you do not already use a status line, merge this entry into the appropriate settings file. Use a quoted absolute path to the command if your launcher has a different PATH.

~~~json
{
  "statusLine": { "type": "command", "command": "amem-activity claude" }
}
~~~

If you already use a custom status line, preserve it. Pass a copy of the same status JSON to `amem-activity claude` and append the returned text in your script. Claude Code decides when the line refreshes.

## Read the display

- **Local** identifies a capture endpoint on the loopback interface. **AlpRouter** identifies the hosted endpoint. **Custom server** identifies another host. A local launcher can still send data to a remote server.
- **MCP** identifies a matching tool event. Its destination may differ from capture. A result count of zero means the response contained no matching records. An unsupported response format gives an unconfirmed result.
- **Saved** requires `inserted=1`. **Unchanged** requires `inserted=0`. A filtered message is skipped. Timeouts and unclear responses never show success. Lack of an event can also mean a missing hook, missing consent, an unsupported host or an event outside the approved workspace.
- The terminal footer shows the latest event for that host and session for up to 15 minutes. Events without matching session IDs cannot appear. The display cannot establish whether an agent relied on a particular result.

## Data flow

The client defaults to the hosted AlpRouter API. `AMEM_BASE_URL` controls capture. `ALPROUTER_BASE_URL` controls the stdio MCP server. Configuring one does not redirect the other. Use only trusted endpoints. The display labels the configured destination, which says nothing about downstream processing.

- Capture sends approved text and event metadata to the configured service. It hashes session and event identifiers before sending them. Common credential patterns and oversized messages are skipped. This filter is incomplete. Keep secrets and confidential content out of captured sessions.
- The display reads only supported Amem tool results to derive counts or a write outcome. It never saves message text, tool arguments, query text, keys, paths or returned facts to the indicator cache. The host has its own logging policy.
- Status line mode keeps one replaceable file per host and session under `~/.amem-activity`. Its name hashes the host and session ID. It contains a timestamp, operation, result code or count, and destination category. Files remain after the display expires. Run `amem-activity clear` to remove local indicators for all sessions. This leaves server records intact.
- In this preview, starting the stdio MCP server with `AMEM_MCP_WRITE_CONSENT=1` separately enables a save tool and deletion preview. Previous ZIPs used the capture consent variable for this too. Keep the new variable unset for read-only tools.

[Codex hooks](https://learn.chatgpt.com/docs/hooks) · [Claude Code hooks](https://code.claude.com/docs/en/hooks) · [Claude Code status line](https://code.claude.com/docs/en/statusline)
