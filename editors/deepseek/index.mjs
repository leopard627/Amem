import { record } from "./host.mjs";
import { randomUUID } from "node:crypto";

export const name = "alprouter-amem-deepseek";
export function apply(ctx) {
  const sessions = new WeakMap();
  ctx.on("session/event", (session, event) => {
    if (event.type !== "user/message" || event.data?.source?.kind !== "user") return;
    if (!sessions.has(session)) sessions.set(session, randomUUID());
    return record("deepseek", session.cwd || (process.env.AMEM_SINGLE_WORKSPACE === "1" ? process.cwd() : undefined), session.id || sessions.get(session), "user", event.data.content, event.data.id);
  });
}
