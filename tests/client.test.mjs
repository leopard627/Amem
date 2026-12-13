import assert from "node:assert/strict";
import test from "node:test";
import { AmemClient } from "../client.mjs";

test("search binds the authenticated subject and returns the server result", async (t) => {
  const memory = new AmemClient({ apiKey: "fixture", subject: "demo", kind: "group" });
  const fetch = t.mock.method(globalThis, "fetch", async (url, options) => {
    assert.equal(url, "https://alprouter.com/api/v1/memory/facts");
    assert.equal(options.redirect, "error");
    assert.equal(options.headers["x-alprouter-memory-group"], "demo");
    assert.equal(options.headers["x-alprouter-memory-user"], undefined);
    assert.deepEqual(JSON.parse(options.body), { action: "search", query: "Which runner?", limit: 3 });
    return Response.json({ results: [] });
  });
  assert.deepEqual(await memory.search({ query: "Which runner?", limit: 3 }), { results: [] });
  assert.equal(fetch.mock.callCount(), 1);
});

test("an uncertain write is never retried automatically", async (t) => {
  const memory = new AmemClient({ apiKey: "fixture", subject: "demo" });
  const fetch = t.mock.method(globalThis, "fetch", async () => new Response(null, { status: 503 }));
  await assert.rejects(memory.add({ consent: true, facts: [] }), { status: 503 });
  assert.equal(fetch.mock.callCount(), 1);
});

test("remote endpoints require HTTPS", () => {
  assert.throws(() => new AmemClient({ apiKey: "fixture", subject: "demo", baseUrl: "http://example.org" }));
});
