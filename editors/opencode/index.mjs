import { record } from "./host.mjs";

export const Amem = async ({ directory }) => ({
  async "chat.message"(input, output) {
    await record("opencode", directory, input.sessionID, "user", output.parts, output.message?.id);
  },
});
