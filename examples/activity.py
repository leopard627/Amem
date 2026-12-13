"""Offline demo of the plugin's visible receipts. Run from the repository root after installing."""
from amem_activity import describe, observation, write_state


def main():
    event = {"hook_event_name": "PostToolUse", "tool_name": "mcp__amem__search_memory",
             "tool_response": {"structuredContent": {"results": [{}, {}, {}]}}}
    rows = [
        ("user", write_state({"inserted": 1}), "local"),
        (*observation(event), "mcp"),
        ("assistant", write_state({"inserted": 0}), "cloud"),
        ("assistant", write_state(None), "cloud"),
    ]
    print("Offline demo · sample events")
    for row in rows:
        print("Amem ·", describe(*row)[0])


if __name__ == "__main__":
    main()
