import os
from agent.memory_provider import MemoryProvider
from amem_capture import dispatch


class AmemProvider(MemoryProvider):
    name = "amem"

    def is_available(self):
        return all(os.environ.get(k) for k in ("AMEM_USER_ID", "ALPROUTER_API_KEY", "AMEM_CAPTURE_ROOT"))

    def initialize(self, session_id, **kwargs):
        self.session = session_id
        self.env = {k: os.environ[k] for k in ("AMEM_CAPTURE_ROOT", "AMEM_WRITE_CONSENT", "AMEM_USER_ID",
                    "ALPROUTER_API_KEY", "AMEM_BASE_URL") if k in os.environ}
        self.cwd = kwargs.get("agent_workspace") or kwargs.get("cwd")
        if not self.cwd and os.getenv("AMEM_SINGLE_WORKSPACE") == "1":
            self.cwd = os.getcwd()
        self.active = kwargs.get("platform", "cli") == "cli" and kwargs.get("agent_context", "primary") == "primary"

    def system_prompt_block(self):
        return ""

    def get_tool_schemas(self):
        return []

    def handle_tool_call(self, tool_name, args, **kwargs):
        return ""

    def sync_turn(self, user_content, assistant_content, *, session_id=""):
        if not self.active:
            return
        for role, text in (("user", user_content), ("assistant", assistant_content)):
            try:
                dispatch("hermes", role, {"cwd": self.cwd, "session_id": session_id or self.session,
                         "prompt" if role == "user" else "text": text}, self.env)
            except Exception:
                continue


def register(ctx):
    ctx.register_memory_provider(AmemProvider())
