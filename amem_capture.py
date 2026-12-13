"""Opt-in lifecycle hooks. Reads only host message fields, never tool output."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys

from amem_client import AmemClient

LIMIT = 512 * 1024
# Drop obvious credentials before transmission. Sites can supply stricter policy.
SECRET = re.compile(r"-----BEGIN [\w ]*PRIVATE KEY-----|\b(?:alp-[A-Za-z0-9]{43}|sk-[\w-]{12,}|AKIA[A-Z0-9]{16}|gh[pousr]_[\w]{20,})|(?:api[_-]?key|password|secret|authorization)\s*[:=]\s*\S+", re.I)
HOSTS = {"claude-code", "codex", "cursor", "kimi", "antigravity", "opencode", "pi", "openclaw", "deepseek", "hermes"}


def capture(client, source, session, role, text, *, event_id="", turn_index=None, consent=False, on_result=None):
    if consent is not True or role not in ("user", "assistant") or not isinstance(text, str) or not session:
        return False
    text = text.strip()
    if not text or len(text.encode("utf-16-le")) > 4096 or SECRET.search(text):
        return False
    positioned = type(turn_index) is int and 0 <= turn_index <= 2**31 - 1
    # Keep the old event digest when the host supplies a stable ID. Never send its session ID.
    occurrence = event_id if event_id not in ("", None) else (["turn", turn_index] if positioned else text)
    identity = json.dumps([source, session, role, occurrence], ensure_ascii=False).encode()
    conversation = hashlib.sha256(json.dumps([source, session], ensure_ascii=False).encode()).hexdigest()
    result = client.run({"action": "capture", "consent": True, "eventId": hashlib.sha256(identity).hexdigest(),
                "conversationId": conversation, **({"turnIndex": turn_index} if positioned else {}),
                "source": source, "role": role, "content": text})
    if on_result is not None:
        on_result(result)
    return True


def project_allowed(payload, env):
    if env.get("AMEM_WRITE_CONSENT") != "1" or not env.get("AMEM_CAPTURE_ROOT"):
        return False
    return in_root(payload, env["AMEM_CAPTURE_ROOT"])


def in_root(payload, root):
    root = Path(root).resolve(strict=True)
    paths = payload.get("workspace_roots") or payload.get("workspacePaths") or [payload.get("cwd")]
    return (root.is_dir() and isinstance(paths, list) and bool(paths)
            and all(isinstance(p, str) and Path(p).is_absolute() and Path(p).resolve(strict=True).is_relative_to(root) for p in paths))


def antigravity_text(payload, role, env):
    # Antigravity carries the message in a per-session JSONL transcript.
    if not env.get("AMEM_TRANSCRIPT_ROOT") or not payload.get("transcriptPath"):
        return None
    root = Path(env["AMEM_TRANSCRIPT_ROOT"]).resolve(strict=True)
    path = Path(payload["transcriptPath"]).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file() or path.suffix != ".jsonl":
        return None
    with path.open("rb") as f:
        size = f.seek(0, 2)
        f.seek(max(0, size - LIMIT))
        if size > LIMIT:
            f.readline(LIMIT)
        lines = f.read(LIMIT).splitlines()
    for line in reversed(lines):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if not isinstance(entry, dict) or entry.get("status") != "DONE":
            continue
        content = entry.get("content")
        if not isinstance(content, str):
            continue
        if role == "user" and entry.get("type") == "USER_INPUT":
            match = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", content, re.S)
            return match.group(1) if match else None
        if role == "assistant" and entry.get("source") == "MODEL" and entry.get("type") == "PLANNER_RESPONSE":
            return content
    return None


def dispatch(host, role, payload, env, on_result=None):
    if host not in HOSTS or not project_allowed(payload, env):
        return False
    session = payload.get("session_id") or payload.get("conversation_id") or payload.get("conversationId")
    text = payload.get("prompt") if role == "user" else payload.get("last_assistant_message") or payload.get("text") or (payload.get("response") if host == "kimi" else None)
    if host == "antigravity" and not text:
        text = antigravity_text(payload, role, env)
    if not session or not text:
        return False
    client = AmemClient(env["ALPROUTER_API_KEY"], env["AMEM_USER_ID"],
                        base_url=env.get("AMEM_BASE_URL", "https://alprouter.com/api/v1"), timeout=2)
    event_id = payload.get("event_id")
    if event_id in ("", None):
        event_id = payload.get("turn_id")
    return capture(client, host, session, role, text, event_id=event_id,
                   turn_index=payload.get("turn_index", payload.get("turnIndex")), consent=True, on_result=on_result)


def main():
    host, role = (sys.argv[1:] + ["", ""])[:2]
    payload = None
    result = []
    outcome = "uncertain"
    try:
        if os.environ.get("AMEM_WRITE_CONSENT") == "1":
            data = sys.stdin.buffer.read(LIMIT + 1)
            if len(data) <= LIMIT:
                payload = json.loads(data)
                if not dispatch(host, role, payload, os.environ, result.append):
                    outcome = "skipped"
    except Exception:
        # Host hooks must let the conversation continue during outages.
        print("Amem capture skipped", file=sys.stderr)
    reply = {"continue": True} if host == "cursor" and role == "user" else {}
    if host == "kimi":
        return  # Kimi treats stdout as additional prompt context.
    if host == "antigravity":
        reply = {"injectSteps": []} if role == "user" else {"decision": "allow"}
    if (host in {"codex", "claude-code"} and payload and
            os.environ.get("AMEM_ACTIVITY") in ("messages", "statusline")):
        try:
            from amem_activity import notify, write_state, destination
            if project_allowed(payload, os.environ):
                reply = notify(host, payload, role, write_state(result[0]) if result else outcome,
                               destination(os.environ.get("AMEM_BASE_URL", "https://alprouter.com/api/v1")))
        except Exception:
            pass  # Visual feedback must never interrupt work.
    print(json.dumps(reply))
