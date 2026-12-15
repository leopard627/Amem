"""Adapters for installations using LangChain / LangGraph or LlamaIndex."""
def _functions(client, allow_write):
    def search_memory(query: str, as_of: str | None = None, limit: int = 5, evidence_topics: list[str] | None = None) -> dict:
        """Find related turns. Supply evidence_topics to require agreement for a single fact."""
        return client.run({"action": "search", "query": query, "adaptive": True, "limit": limit,
                           **({"evidenceTopics": evidence_topics} if evidence_topics is not None else {}),
                           **({"asOf": as_of} if as_of else {})}, agent_tools=True)

    def read_memory(topic: str, as_of: str | None = None) -> dict:
        """Read one current or historical fact from the authorized subject."""
        return client.run({"action": "get", "topic": topic, **({"asOf": as_of} if as_of else {})}, agent_tools=True)

    def remember_fact(topic: str, content: str, effective_at: str) -> dict:
        """Save a consented business fact. Reuse its topic when it changes."""
        return client.run({"action": "add", "consent": True, "effectiveAt": effective_at,
                           "facts": [{"topic": topic, "content": content, "categories": ["agent"]}]}, agent_tools=True)

    def preview_forget(topic: str) -> dict:
        """Preview the scope of deletion without erasing any records."""
        return client.run({"action": "forget", "topics": [topic], "preview": True}, agent_tools=True)

    return [search_memory, read_memory] + ([remember_fact, preview_forget] if allow_write else [])


def langchain_tools(client, *, allow_write=False):
    from langchain_core.tools import StructuredTool
    return [StructuredTool.from_function(fn) for fn in _functions(client, allow_write)]


def llamaindex_tools(client, *, allow_write=False):
    from llama_index.core.tools import FunctionTool
    return [FunctionTool.from_defaults(fn=fn) for fn in _functions(client, allow_write)]


def register_mcp_tools(server, client, *, allow_write=False):
    for fn in _functions(client, allow_write):
        server.tool()(fn)

def openai_agent_tools(client, *, allow_write=False):
    from agents import function_tool
    return [function_tool(fn) for fn in _functions(client, allow_write)]


def google_adk_tools(client, *, allow_write=False):
    from google.adk.tools import FunctionTool
    return [FunctionTool(func=fn) for fn in _functions(client, allow_write)]


def autogen_tools(client, *, allow_write=False):
    from autogen_core.tools import FunctionTool
    return [FunctionTool(fn, description=fn.__doc__) for fn in _functions(client, allow_write)]
