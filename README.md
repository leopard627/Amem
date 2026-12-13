<p align="center"><a href="https://alprouter.com/en/addons/amem"><img src="docs/amem.webp" width="226" alt="Amem"></a></p>

<h1 align="center">Amem</h1>
<p align="center">Long-term memory for AI applications and coding agents</p>
<p align="center"><a href="README.ko.md">한국어</a> · <a href="https://alprouter.com/en/addons/amem">Product</a> · <a href="https://alprouter.com/en/docs/amem">API docs</a> · <a href="docs/ACTIVITY.md">Codex &amp; Claude Code</a></p>

Your team chose pnpm last week. Today you start a new coding session in another editor. With Amem, the agent can retrieve that decision and its source without replaying the entire conversation.

This is the official client repository for [Amem by AlpRouter](https://alprouter.com/en/addons/amem). It contains the Python and JavaScript SDKs, an MCP server that connects to the Amem API, and editor integrations. The hosted memory service runs separately. You can use it with your existing model provider.

## Try the activity display offline

The preview adds optional feedback for Codex and Claude Code. This demo uses sample events, needs no key and sends no data.

~~~sh
git clone https://github.com/leopard627/Amem.git
cd Amem
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
python examples/activity.py
~~~

~~~text
Amem · Local · Prompt saved
Amem · MCP · Search 3
Amem · AlpRouter · Reply unchanged
Amem · AlpRouter · Reply save unconfirmed
~~~

A save receipt requires a server response. A timeout stays unconfirmed. Search counts describe returned records. They cannot tell you which records the model used.

[Connect an editor and enable the preview](docs/ACTIVITY.md) · [한국어 설정](docs/ACTIVITY.ko.md)

## Use the API

Enable Amem for your organization and create a [project key](https://alprouter.com/keys/new?purpose=amem). Keep `ALPROUTER_API_KEY` in your server environment. Set `AMEM_SUBJECT_ID` to a stable identifier from the authenticated session. Verify project and subject access before each call. These examples send requests to the hosted service and count toward usage.

### Python

After the participant opts in, store a decision once and look it up by meaning in a later session.

~~~python
import os
from datetime import datetime, timezone
from amem_client import AmemClient

memory = AmemClient(os.environ["ALPROUTER_API_KEY"], os.environ["AMEM_SUBJECT_ID"])
memory.add({
    "consent": True,
    "effectiveAt": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
    "facts": [{
        "topic": "build.package-manager",
        "content": "Use pnpm for the web app.",
        "source": "docs/build.md",
    }],
})
matches = memory.search({"query": "Which package manager should I use?", "limit": 3})
print(len(matches["results"]))
~~~

### JavaScript and TypeScript

From a Node.js application, run `npm install /absolute/path/to/Amem`. To retrieve the same record, use the same authorized project and subject.

~~~js
import { AmemClient } from "@alprouter/amem";

const memory = new AmemClient({
  apiKey: process.env.ALPROUTER_API_KEY,
  subject: process.env.AMEM_SUBJECT_ID,
});
const { fact } = await memory.get({ topic: "build.package-manager" });
console.log(fact?.source);
~~~

## Choose an integration

| Use case | Start here |
| --- | --- |
| Check what was saved or retrieved in Codex or Claude Code | [Activity display](docs/ACTIVITY.md) |
| Let an agent find and read memory | [MCP over HTTP or stdio](docs/INTEGRATIONS.md#agent-and-application-integration) · [stdio entry point](mcp_server.py) |
| Recall a past value, trace its source or remove a record | [Memory operations](docs/INTEGRATIONS.md#operations) |
| Reduce repetitive build and test logs locally | [amem-output](docs/INTEGRATIONS.md#reduce-tool-output-before-it-reaches-the-model) |
| Connect other editors or a voice assistant | [Complete integration guide](docs/INTEGRATIONS.md) |

## Privacy and development

- Capture is off by default. Opt in only for workspaces where saving messages is allowed. Review [data flow and permissions](docs/ACTIVITY.md#data-flow) first.
- The preview keeps the stdio MCP write permission separate from capture consent. Read [the migration note](docs/ACTIVITY.md#data-flow) if you used a previous ZIP.
- Python 3.10+ and Node.js 18+ are supported by the respective clients. Use recent versions for development. See [contributing](CONTRIBUTING.md) for offline tests.
- This working tree builds on the 0.4.4 client bundle. Activity indicators are a source preview. Installing an earlier package will not add them.

The client code is distributed under [Apache License 2.0](LICENSE). The Amem and AlpRouter names and logos identify their respective products.
