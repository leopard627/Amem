import { record } from "./host.mjs";

const plugin = {
  id: "alprouter-amem-openclaw",
  register(api) {
    api.on("agent_end", async (event, ctx) => {
      if (!event.success || !Array.isArray(event.messages)) return;
      const messages = [...event.messages].reverse();
      for (const role of ["user", "assistant"]) {
        const message = messages.find(m => m?.role === role);
        if (message) await record("openclaw", ctx.workspaceDir, ctx.sessionId || ctx.sessionKey, role, message.content, message.id);
      }
    });
  },
};

export default plugin;
