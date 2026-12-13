"""Optional per-session activity. The UI never sends a request to Amem."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import time
from urllib.parse import urlsplit

LIMIT = 512 * 1024
TOOLS = re.compile(r"mcp__(?:amem|plugin_amem_amem)__(search_memory|read_memory|remember_fact)")
LABELS = {
    "user": ("질문", "Prompt"), "assistant": ("답변", "Reply"), "fact": ("기억", "Memory"),
    "save": ("저장됨", "saved"), "same": ("기존 기록 유지", "unchanged"),
    "skipped": ("저장 제외", "skipped"), "uncertain": ("저장 미확인", "save unconfirmed"),
    "search": ("검색", "Search"), "read": ("조회", "Read"),
    "unknown": ("결과 미확인", "unconfirmed"), "idle": ("최근 활동 없음", "No recent activity"),
    "local": ("로컬", "Local"), "cloud": ("AlpRouter", "AlpRouter"),
    "custom": ("별도 서버", "Custom server"), "mcp": ("MCP", "MCP"),
}
HOSTS = {"codex", "claude-code"}


def destination(url):
    host = urlsplit(url).hostname
    if host in ("127.0.0.1", "::1", "localhost"):
        return "local"
    return "cloud" if host == "alprouter.com" else "custom"


def write_state(value):
    n = value.get("inserted") if isinstance(value, dict) else None
    return {0: "same", 1: "save"}.get(n, "uncertain") if type(n) is int else "uncertain"


def observation(event):
    """Parse declared result fields only. Do not follow links or print any returned strings."""
    match = TOOLS.fullmatch(event.get("tool_name", ""))
    if not match:
        return None
    action = {"search_memory": "search", "read_memory": "read", "remember_fact": "fact"}[match[1]]
    fallback = (action, "uncertain" if action == "fact" else "unknown")
    if event.get("hook_event_name") != "PostToolUse":
        return fallback
    result = event.get("tool_response")
    if isinstance(result, dict):
        if result.get("isError") or result.get("is_error") or result.get("error"):
            return fallback
        if "structuredContent" in result:
            result = result["structuredContent"]
        elif "content" in result:
            result = result["content"]
    if isinstance(result, list) and len(result) == 1 and isinstance(result[0], dict) and result[0].get("type") == "text":
        result = result[0].get("text")
    if isinstance(result, str):
        try:
            result = json.loads(result)
        except ValueError:
            return fallback
    if not isinstance(result, dict) or result.get("isError") or result.get("error"):
        return fallback
    if action == "fact":
        return action, write_state(result)
    if action == "search" and isinstance(result.get("results"), list) and len(result["results"]) <= 200:
        return action, len(result["results"])
    if action == "read" and "fact" in result:
        if result["fact"] is None:
            return action, 0
        if isinstance(result["fact"], dict):
            return action, 1
    return fallback


def label(key):
    return LABELS[key][0 if os.getenv("AMEM_ACTIVITY_LANG", os.getenv("LANG", "")).lower().startswith("ko") else 1]


def describe(action, outcome, target):
    if action not in ("user", "assistant", "fact", "search", "read") or target not in ("local", "cloud", "custom", "mcp"):
        raise ValueError
    if type(outcome) is int and 0 <= outcome <= 200:
        message = f"{label(action)} {outcome}" + ("건" if label("local") == "로컬" else "")
        color = "info" if outcome else "secondary"
    else:
        if outcome not in ("save", "same", "skipped", "uncertain", "unknown"):
            raise ValueError
        message = f"{label(action)} {label(outcome)}"
        color = {"save": "success", "same": "info", "skipped": "secondary"}.get(outcome, "warning")
    return f"{label(target)} · {message}", color


def location(host, session, create=False):
    if host not in HOSTS or not isinstance(session, str) or not session:
        raise ValueError
    root = Path.home() / ".amem-activity"
    if create:
        root.mkdir(mode=0o700, exist_ok=True)
    meta = root.lstat()
    if not stat.S_ISDIR(meta.st_mode) or meta.st_uid != os.getuid() or meta.st_mode & 0o077:
        raise PermissionError
    return root / (hashlib.sha256((host + "\0" + session).encode()).hexdigest() + ".json")


def notify(host, payload, action, outcome, target):
    text, _ = describe(action, outcome, target)
    mode = os.getenv("AMEM_ACTIVITY")
    if mode == "messages":
        return {"systemMessage": "Amem · " + text}
    if mode == "statusline":
        path = location(host, payload.get("session_id"), create=True)
        with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as f:
            json.dump([int(time.time()), action, outcome, target], f)
        try:
            os.replace(f.name, path)
        finally:
            Path(f.name).unlink(missing_ok=True)
    return {}


def recent(host, session):
    if os.getenv("AMEM_ACTIVITY") != "statusline":
        return label("idle"), "secondary"
    try:
        path = location(host, session)
        meta = path.lstat()
        if not stat.S_ISREG(meta.st_mode) or meta.st_size > 128 or meta.st_mode & 0o077 or meta.st_uid != os.getuid():
            raise ValueError
        timestamp, action, outcome, target = json.loads(path.read_bytes())
        if type(timestamp) is int and 0 <= time.time() - timestamp < 900:
            text, color = describe(action, outcome, target)
            return text + " · " + time.strftime("%H:%M", time.localtime(timestamp)), color
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return label("idle"), "secondary"


def clear():
    """Delete only status snapshots belonging to the current OS user."""
    try:
        root = location("codex", "cleanup").parent
    except FileNotFoundError:
        return
    for item in root.iterdir():
        if re.fullmatch(r"[a-f0-9]{64}\.json", item.name) and stat.S_ISREG(item.lstat().st_mode):
            item.unlink(missing_ok=True)


def observe(host, payload):
    if host not in HOSTS or os.getenv("AMEM_ACTIVITY") not in ("messages", "statusline"):
        return {}
    # Reading the result locally does not grant permission to capture messages.
    from amem_capture import in_root
    root = os.getenv("AMEM_CAPTURE_ROOT")
    if not root or not in_root(payload, root):
        return {}
    detail = observation(payload)
    return notify(host, payload, *detail, "mcp") if detail else {}


URI = "ui://amem-activity/statusline"


def respond(method, params):
    if method == "initialize":
        return {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}, "resources": {}},
                "serverInfo": {"name": "amem-activity", "version": "0.1.0"}}
    if method == "tools/list":
        return {"tools": [{"name": "amem_activity", "title": "Amem", "description": "Local Amem status line",
                "inputSchema": {"type": "object", "properties": {}}, "annotations": {"readOnlyHint": True},
                "_meta": {"openai/ui": {"entrypoints": [{"type": "statusline", "resourceUri": URI}]}}}]}
    if method == "tools/call" and params.get("name") == "amem_activity":
        return {"content": [{"type": "text", "text": "Select Amem in /statusline."}]}
    if method == "resources/list":
        return {"resources": [{"name": "Amem", "uri": URI, "mimeType": "application/json"}]}
    if method == "resources/templates/list":
        return {"resourceTemplates": []}
    if method == "resources/read" and params.get("uri") == URI:
        state = params.get("_meta", {}).get("com.openai/codex-statusline-state", {})
        text, color = recent("codex", state.get("thread", {}).get("id"))
        tree = {"type": "row", "props": {"gap": 1, "wrap": "wrap"}, "children": [
            {"type": "badge", "props": {"color": color}, "children": ["Amem"]},
            {"type": "text", "children": [text]}]}
        return {"contents": [{"uri": URI, "mimeType": "application/json", "text": json.dumps(tree)}]}
    if method == "ping":
        return {}
    raise KeyError


def serve():
    for line in sys.stdin.buffer:
        reply = {"jsonrpc": "2.0", "id": None}
        try:
            request = json.loads(line)
            if not isinstance(request, dict) or not isinstance(request.get("method"), str):
                raise ValueError
            if "id" not in request:
                continue
            reply["id"] = request["id"]
            reply["result"] = respond(request["method"], request.get("params", {}))
        except KeyError:
            reply["error"] = {"code": -32601, "message": "Unknown method"}
        except (ValueError, AttributeError, TypeError, RecursionError):
            reply["error"] = {"code": -32602, "message": "Invalid request"}
        print(json.dumps(reply), flush=True)


def main():
    mode, host = (sys.argv[1:] + ["", ""])[:2]
    if mode == "codex":
        return serve()
    if mode == "clear":
        return clear()
    if mode == "observe" and os.getenv("AMEM_ACTIVITY") not in ("messages", "statusline"):
        print("{}")
        return
    try:
        data = sys.stdin.buffer.read(LIMIT + 1)
        event = json.loads(data) if len(data) <= LIMIT else {}
        if mode == "observe":
            print(json.dumps(observe(host, event)))
            return
        if mode == "claude":
            print("Amem · " + recent("claude-code", event.get("session_id"))[0])
            return
    except Exception:
        pass
    print("{}" if mode == "observe" else "")


if __name__ == "__main__":
    main()
