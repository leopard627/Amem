# Amem memory API and integrations

An AlpRouter project can store a delivery date once, revise it a week later and answer both “when is it due?” and “what did we agree last week?” The application can call Amem independently of its chat model. The examples below assume an organization with Amem enabled and a server-side project key. Bind the client to an authenticated user, agent or authorized group. An existing identifier such as `customer-42` works. IDs accept 1–128 visible ASCII characters without spaces. Legacy UUID v4 IDs are case-insensitive. Other IDs are case-sensitive.

## Save and recall

From the repository root, set `ALPROUTER_API_KEY` and `AMEM_SUBJECT_ID` in the server environment. The application obtains consent and authorizes the subject before constructing the client.

~~~python
from datetime import datetime, timezone
import os
from amem_client import AmemClient

memory = AmemClient(os.environ["ALPROUTER_API_KEY"], os.environ["AMEM_SUBJECT_ID"],
                    base_url=os.getenv("ALPROUTER_BASE_URL", "https://alprouter.com/api/v1"))
observed = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
memory.add({"consent": True, "effectiveAt": observed,
            "facts": [{"topic": "order-17.delivery", "content": "Delivery is December 18.",
                       "source": "PO-17", "entities": ["PO-17"], "categories": ["orders"]}]})
print(memory.get({"topic": "order-17.delivery", "asOf": observed})["fact"])
~~~

~~~js
import { AmemClient } from "@alprouter/amem";

const memory = new AmemClient({
  apiKey: process.env.ALPROUTER_API_KEY,
  subject: process.env.AMEM_SUBJECT_ID,
  baseUrl: process.env.ALPROUTER_BASE_URL,
});
const { results } = await memory.search({ query: "When is order 17 due?", limit: 3 });
~~~

Use `kind="group"` in Python or `kind: "group"` in JavaScript for an authorized group. Agent and run names in a request narrow the namespace. A project credential has access to that project's subjects. The application determines who can read each subject or act on behalf of a group.

## Client capabilities

The agent tools accept writes only with consent. They expose a deletion preview, never a deletion action. Protect direct calls by setting the project's deletion policy to approval with your management key. Keep management credentials out of agent processes. The REST API and run method still support direct deletion on unprotected projects.

Use review with up to 32 pairs of sentence and topic. It checks stored records, with no generation. Supported means a verbatim match after whitespace and punctuation normalization. Conflict flags specific incompatible workflow states. Other wording returns unverified. A queued review requires consent.

## Operations

| Need | Amem operation and behavior |
| --- | --- |
| Store and revise | `add` and `import` accept up to 1,000 items within the request size limit. Reuse a topic and supply the change's effective time. Exact retries are idempotent. A conflicting write at the same time fails the whole batch. |
| Learn from conversations and files | `extract` takes a conversation, optional categories and extraction instructions. `document` accepts base64 UTF-8 text, MDX, PDF, PNG and JPEG. PDF conversion covers the first 16 pages. PDF pages without a text layer use OCR, including scans between searchable pages. Hosted OCR reads Korean and English by default. |
| Find relevant facts | `search` finds records relevant to a natural-language query. It returns a score from 0 to 1. Set `threshold`, `limit`, `graph`, `decay` or `rerank`. `traverse` follows shared entities up to three hops. Nested `all`, `any` and `none` filters work on topic, source, category, entity, effective time, expiry or metadata. |
| Trace a decision across documents | Attach a versioned document ID as `source` and shared project identifiers as `entities` on `document` or `extract`. The HTTP `provenance` action looks up all retained versions by file or shared entity. Filter by effective time or explicitly mentioned dates. |
| Recall a time or profile | `get`, `list` and `profile` take an optional `asOf`. `history` uses `before` for revision pagination. Explicit ISO timestamps are exact. Historical cues in Korean and English cover common date forms. |
| Answer and summarize | `answer` returns a verbatim answer and its source. An empty lookup returns null before generation. `summary` returns a filtered generated summary, source topics and a truncation flag. `consolidate` saves a derived fact with lineage. |
| Improve future recall | `feedback` applies a rating from −2 through 1 to a specific revision. `configure` sets extraction instructions, categories and decay by namespace. With consent, set `weave: true` to group related turns and preserve their sources. Editing or forgetting a source invalidates dependent summaries. |
| Export | `export` projects fields (for example `{"columns":{"note":"content","warehouse":"metadata.site"}}`). Continue with the returned `asOf`, `snapshot` and `next` as `after`. A changed snapshot returns 409. `structured_export` generates a filtered object and validates the response against a supplied JSON Schema. Supported shapes include nested objects, arrays, scalar types, enums, bounded strings, alternatives and local references to definitions. |
| Background processing | `enqueue` accepts an `operation` of type `extract`, `document`, `export` or `structured_export`. Fetch its receipt with `{"action":"job","id":"…"}`. `cancel` deletes queued input and results. Each subject can hold eight jobs, for up to one hour each. An intervening memory change can mark a job stale. Resubmit against the latest data. |
| Erase | `forget` erases named topics, all their versions, dependent summaries and outstanding subject jobs. `withdraw()` erases all business memory for the subject across its namespaces. HTTP DELETE on `/memory` also erases preferences. |

Search accepts a `limit` from 1 to 200 and defaults to 5. With `rerank: true`, a search with at least two matches sends the first 32 or fewer to the model in one call. For limits up to 32, reranking returns only the matches selected by the model. For larger limits, selected matches come first and the remaining matches follow in their original order up to the limit. Each match retains its retrieval score.

For user preferences call `get_preferences()`, `put_preferences({"consent": True, "preferences": {"language": "en"}})` or `delete_preferences()`. Use `events({"limit": 10})` to page through project activity, `report_savings({"requestId": request_id, "beforeTokens": 200, "afterTokens": 80})` to report a comparison, and `withdraw_all()` to erase both facts and preferences. The JavaScript names are `getPreferences`, `putPreferences`, `deletePreferences`, `events`, `reportSavings` and `withdrawAll`.

HTTP errors expose `status`, `code` and `message` on `AmemError`. The default timeout per attempt is 150 seconds (`timeout` in Python, `timeoutMs` in JavaScript). On HTTP 429 and 5xx the SDKs retry at most twice with 100 and 200 ms backoff for get, history, provenance, list, profile, settings, traverse, job, export with explicit asOf, events and preferences GET. A longer Retry-After in seconds takes precedence. If it exceeds the configured timeout the SDK returns the HTTP error immediately. Search can reinforce recall and generation can incur model costs. These operations and all mutations use one attempt.

For natural-language corrections, `extract` asks the configured model to reuse existing topics. Applications that know the object's identifier can guarantee a revision by submitting `add` with a stable topic.

## Install the client

For this checkout, run `python -m pip install .` from the repository root in an isolated virtual environment. For Node, run `npm install /path/to/Amem` from your application directory. Python 3.10+ supports the same methods on `AmemClient` and `AsyncAmemClient` (use `await` on the latter). The distribution name is `alprouter-amem`. Both SDKs accept a single object of API fields per action. Use `import_` and `structured_export` in Python, and `import` and `structuredExport` in JavaScript. `run` still accepts the original JSON operation. In Node, import `AmemClient` from `@alprouter/amem`. Run the installed CLI with the same server-side environment as the SDK:

~~~sh
echo '{"action":"get","topic":"order-17.delivery"}' | amem
~~~

## Reduce tool output before it reaches the model

On macOS or Linux, install the Python package from the repository root. From your project directory, start a session in the shell used for your coding tool. Run the pipeline as one tool command, so the model receives only its final stdout. The local output CLI works independently of the memory API, with no key, capture hooks or model call.

~~~sh
export AMEM_OUTPUT_SESSION="$(amem-output start)"
set -o pipefail
pnpm test 2>&1 | amem-output pack tests
pnpm build 2>&1 | amem-output pack next-build
amem-output usage
~~~

Use a fresh session per coding conversation. Keep the working directory and session environment consistent for later commands. For hosts that launch a fresh shell per command, export the session in the parent environment and enable pipefail in each pipeline. The pipeline merges stdout and stderr. Use it with noninteractive test/build commands. Do not pipe source files or diffs into the filter.

The test filter recognizes consecutive Jest PASS file lines, Vitest passing file summaries and pytest verbose PASSED rows. The build filter recognizes route rows under a Next.js route-table header. Unknown lines, warnings and failure reports pass through. Output larger than 4 MiB, binary data and recognized patches pass through. Only compacted ranges are kept in a private local cache. A marker contains a runnable `amem-output read REF FIRST LAST` command. Narrow the inclusive range to retrieve fewer lines. A different session or working directory cannot read the range. References expire 24 hours after session creation. Expired entries are cleaned on the next cache access. Run `amem-output clear` for immediate deletion.

`usage` reports bytes before and after filtering and bytes read back. Token estimates use four UTF-8 bytes per token. To model cost, supply your own per-million input prices, expected cache fraction (applied to both scenarios), and any extra input tokens for follow-up instructions or retries not already counted. For example, `amem-output usage --input-rate 2 --cached-rate 0.2 --cached-fraction 0.5 --extra-input-tokens 300`. A negative result means the extra input outweighed the reduction. Estimates cover measured log output in this session. They exclude model output, provider-specific tokenization and cache changes. Provider usage and charges are available from the provider.

## Agent and application integration

- **MCP over HTTP.** Use `/api/v1/memory/mcp` with a trusted client that can set `Authorization: Bearer …` and `x-alprouter-memory-user` (or the agent/group header). The stateless Streamable HTTP endpoint exposes `read_memory` and `search_memory`. A trusted launcher can also grant `remember_fact` and `preview_forget` by setting `x-alprouter-amem-tools: write` after obtaining consent.
- **MCP over stdio.** Install `pip install -r requirements-mcp.txt` and launch `python mcp_server.py` with the two environment variables above. Optional variables are `AMEM_SUBJECT_KIND`, `ALPROUTER_BASE_URL` and `AMEM_MCP_WRITE_CONSENT=1`. Start one process per authorized subject. In this preview, opting in to automatic message capture no longer enables writable stdio MCP tools.
- **LangChain and LangGraph.** With `langchain-core` installed, call `amem_frameworks.langchain_tools(memory)` and pass the returned tools to the agent or tool node. LangGraph consumes the same LangChain tool objects.
- **LlamaIndex.** Install `llama-index-core`. Pass the result of `amem_frameworks.llamaindex_tools(memory)` to the agent. Both Python adapters accept `allow_write=True` after consent.
- **Vercel AI SDK.** With `ai` and `zod` installed in the consuming Node project, import `amemTools` from `@alprouter/amem/vercel`. Pass `tools: amemTools(memory)` to the agent. The second argument accepts `{ allowWrite: true }`.
- **OpenAI Agents SDK, Google ADK and Microsoft AutoGen.** Install the selected framework, import `openai_agent_tools`, `google_adk_tools` or `autogen_tools` from `amem_frameworks`, and attach the returned tools to the agent. Each tool closes over the subject chosen by the application. Provider model credentials are independent of the Amem client.
- **n8n and Zapier HTTP steps.** Configure a POST to `/api/v1/memory/facts`, a bearer credential, the subject header supplied by the trusted workflow, and a JSON body such as `{"action":"search","query":"Which bay receives order 17?","limit":3}`. Select matching content from `results`. This uses each workflow builder's HTTP action.
- **OpenAI-compatible chat.** On AlpRouter's Chat Completions API, `x-alprouter-memory-facts: search` with the subject header includes relevant records as user-level reference data. Applications using their own model endpoint can retrieve context with either SDK.

## Project administration and events

Organization management credentials can GET, PATCH or DELETE `/memory/projects/{projectId}/settings`. A project is identified by its API key ID, which survives rotation of the key's secret. PATCH changes only the supplied settings. `instructions`, `categories` and `decay` provide defaults for subjects without an explicit namespace policy.

A `model` configuration contains `provider` (openai, anthropic, openrouter or azure), `model`, `secret` and, for Azure, `azureResource`. A `webhook` configuration contains the approved HTTPS callback URL and a signing secret of at least 32 characters. The service encrypts credentials submitted by an authorized administrator. GET returns configuration metadata. PATCH with `null` clears the corresponding customer configuration.

To select that project's text model for a synchronous extraction, rerank, summary, answer or generated export, set `x-alprouter-amem-model: project`. The Python and Node clients accept `project_model=True` and `{projectModel:true}` respectively. This sends the relevant input and candidate records to the chosen provider, which charges the associated account. Model-based background jobs use the service's configured model. Amem Weave groups quoted conversation turns without calling a generative model.

GET `/memory/events` with a project key returns seven days of content-free activity. Use the returned `next` as `before`. Webhooks deliver mutation notifications containing an event ID, type, project ID and timestamp. Verify the lowercase hex HMAC-SHA256 of `x-amem-timestamp + "." + raw_request_body` with the project's signing secret in constant time, enforce a short clock tolerance and deduplicate on the event ID. The server retries failed deliveries with the same ID, up to ten attempts. Outstanding events expire after seven days.

## Retention and limits

Each subject can retain 2,000 unexpired fact revisions by default. Organizations can request a higher limit and receive a capacity warning at 80% of their current limit. New revisions use the organization’s retention period (30, 90 or 365 days). UTF-8 text and MDX accept up to 64 KiB. PDF, PNG and JPEG accept up to 1 MiB of decoded file bytes.

## Coding tool capture

Keep the clone in a persistent directory, create a Python virtual environment and install the bundle with `python -m pip install .`. Make its `amem-capture` executable available on the host application's PATH. Set `AMEM_WRITE_CONSENT=1` only after opting in, `AMEM_CAPTURE_ROOT` to the absolute approved project directory, `AMEM_USER_ID` to the authenticated user's ID, and `ALPROUTER_API_KEY` to the Amem project key. For local testing set `AMEM_BASE_URL` to your local API root. Keep those variables in the host environment. Credentials do not belong in project/plugin manifests.

| Host | Local registration from the unpacked bundle | Messages |
| --- | --- | --- |
| Claude Code | Start with `claude --plugin-dir /absolute/path/to/editors/claude-code` | UserPromptSubmit and Stop when the host supplies the final reply |
| Codex | From the repository root run `codex plugin marketplace add .` then `codex plugin add amem@alprouter` | UserPromptSubmit and Stop |
| Cursor | Load the local plugin in `editors/cursor` or merge its hooks/hooks.json into the workspace .cursor/hooks.json | beforeSubmitPrompt and afterAgentResponse |
| Kimi Code | Register `editors/kimi/kimi.plugin.json` with the plugin manager | User prompt and response when present in the event |
| Antigravity | Load the plugin and hooks in `editors/antigravity`. Set AMEM_TRANSCRIPT_ROOT to the trusted transcript directory for this project. | Completed user request and final planner reply, read from a bounded JSONL tail |
| OpenCode | Add the absolute file URL to `editors/opencode/index.mjs` to the OpenCode config's plugin array | User message parts |
| Pi | Start with `pi -e /absolute/path/to/editors/pi/index.mjs` | User prompt before agent start |
| OpenClaw | Install the local `editors/openclaw` package with `openclaw plugins install -l /absolute/path/to/editors/openclaw` and enable it | Last user and assistant messages on successful agent end |
| DeepSeek Harness | Register the unpacked `editors/deepseek` package as a Cordis plugin in the harness configuration | User-authored session/event text. If the harness omits cwd, start a dedicated single-workspace process with AMEM_SINGLE_WORKSPACE=1 |
| Hermes Agent | Load the `editors/hermes` directory as a local Hermes plugin, select the amem memory provider and install the Python bundle in Hermes's environment | User and assistant text in primary CLI sessions. For older hosts missing agent_workspace, run a dedicated process with AMEM_SINGLE_WORKSPACE=1 |

Use the hosted/stdio MCP integration for explicit recall. The capture hook sends eligible prompt and reply text. The separate [activity display](ACTIVITY.md) reads matching MCP result fields locally when enabled. It never uploads tool output. The bounded message filter skips common credential patterns, oversized messages and incomplete events. This filter is not a comprehensive secret scanner. Identical events have one stored topic and retain their original expiry; hosts without stable turn IDs coalesce identical role/text within a session. When an integration reports a capture error, the host conversation continues. Stop collection before withdrawing via the API. Captured turns count toward the subject’s configured revision limit.

## Voice

Use one consenting participant per recorder. In an authenticated single-user LiveKit session call `recorder.livekit(session)`; remove its listener with `session.off("conversation_item_added", callback)` when reusing a session. In Pipecat insert `recorder.pipecat(participant=transport_user_id)` immediately after an STT that emits TranscriptionFrame with finalized=True. In ElevenLabs use `Conversation(..., **recorder.elevenlabs())` with the synchronous SDK. Call `recorder.close()` after callbacks stop and before erasing a subject. This drains accepted events off the audio thread. The queue holds 32 events; a slow or unreachable gateway increments the recorder's dropped or failed count. Only text reaches the memory API. Initialize the AmemClient with a short request timeout.

## Related turns and verified values

For a consenting participant, send a stable event digest with every capture. Use a SHA-256 digest for `conversationId` and a zero-based `turnIndex` when the host knows the position. Otherwise, omit the position and let the server assign it in arrival order. The capture adapters hash the session ID locally. A hook without an event ID or position can merge identical messages. ElevenLabs callbacks without IDs are separate occurrences, so a redelivered callback can be recorded twice. Check `failed`, `dropped` and `skipped` after closing a voice recorder.

Keep the project key in the trusted server. The bundled agent tools request the narrower agent scope with `x-alprouter-amem-audience: agent`. Custom tools can use `{ agentTools: true }` in JavaScript or `run(operation, agent_tools=True)` in Python. The header restricts an application request. Anyone holding the raw project key can omit it. Configure a separate project per business purpose and a restrictive application allowlist. Delivery rules require management approval for deletion, including management-only previews. To allow agent saves under these rules, include `agent` in both the application and agent category lists.

Use `adaptive: true` with search to review related turns while keeping the result count bounded by `limit`. The agent search tools enable this mode. For questions about the user’s own history, answer also accepts `adaptive: true`. It is off by default and keeps the same 7,000-token evidence budget. For a supported calculation, pass `calculation` to answer. The text remains a verbatim quote. Read the separate value, unit and cited operands. A null calculation means the operation could not be verified. Check the source records for completeness before acting on the result.

~~~python
matches = memory.search({"query": "How many notebooks did I order?", "adaptive": True, "limit": 3})
result = memory.answer({"query": "How many units remain on PO-91 after cancellation?", "calculation": "net"})
if result.get("calculation"):
    print(result["calculation"]["value"], result["calculation"]["unit"])
~~~

Supported operations include `sum`, absolute `difference`, `compare` (−1, 0 or 1 in citation order), `net` (one order and one cancellation with the same ID), `elapsed_days` (absolute calendar-day difference) and `count` (distinct cited IDs). These operations cover the cited evidence only.

## Amem Weave and Codex handoff

Amem Weave is an opt-in feature for custom and trial plans. Send `weave` in `configure` alongside the settings you want to retain. A configure request replaces the namespace policy. Read the toggle from `settings.weave`. Older configuration requests are accepted on upgraded servers. Decay now breaks relevance ties and preserves explicitly ordered decisions.

Codex handoff is separately opt-in. With the existing capture consent, root, user and key configured, set `AMEM_WEAVE_RESUME=1` for the hook and your shell. From the authorized workspace, save a short reviewed note without secrets or personal data.

~~~sh
amem-capture codex checkpoint <<'JSON'
{"work":"Export tests","decision":"Keep CSV headers stable","next":"Check the UTF-8 fixture"}
JSON
~~~

On the first prompt in another session, the hook verifies the current note through the agent read policy. It checks the note against a private local receipt bound to this workspace, key and subject. Only the reviewed fields are eligible. Raw chat is never automatically injected. A deleted, changed, inaccessible or more than seven-day-old note is skipped. Unset the flag to stop restoring notes.

Use the same subject and namespace to read, update and check the policy. This example uses the default namespace after the user has consented.

~~~python
settings = memory.settings()["settings"]
memory.configure({**settings, "consent": True, "weave": True})
print(memory.settings()["settings"]["weave"])
~~~

~~~js
const { settings } = await memory.settings();
await memory.configure({ ...settings, consent: true, weave: true });
console.log((await memory.settings()).settings.weave);
~~~

[Read the full guide](https://alprouter.com/en/docs/amem-facts#weave). The 0.4.7 clients also include `knowledge` for comparing sources, `retire` for ending a revision and `evidenceTopics` for checking a specific set of records.
