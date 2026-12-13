import { record } from "./host.mjs";

export default function activate(pi) {
  pi.on("before_agent_start", async (event, ctx) => {
    await record("pi", ctx.cwd, ctx.sessionManager.getSessionId(), "user", event.prompt);
  });
}
