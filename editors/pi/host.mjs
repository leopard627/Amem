// Keep this file with the editors directory when registering a local plugin.
import { spawn } from "node:child_process";

export function messageText(content) {
  if (typeof content === "string") return content;
  if (!Array.isArray(content)) return "";
  return content.filter(p => p?.type === "text" && !p.synthetic && !p.ignored && typeof p.text === "string").map(p => p.text).join("\n");
}

export function record(host, cwd, session, role, content, id) {
  if (process.env.AMEM_WRITE_CONSENT !== "1" || !cwd || !session) return;
  const text = messageText(content);
  if (!text || text.length > 2048) return;
  return new Promise(resolve => {
    const child = spawn("amem-capture", [host, role], {stdio: ["pipe", "ignore", "ignore"], timeout: 3000});
    child.on("error", resolve);
    child.on("close", resolve);
    child.stdin.on("error", () => {});
    child.stdin.end(JSON.stringify({cwd, session_id: session, event_id: id, [role === "user" ? "prompt" : "text"]: text}));
  });
}
