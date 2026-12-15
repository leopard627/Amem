const reads = new Set(["get", "knowledge", "history", "provenance", "list", "profile", "settings", "traverse", "job"]);

export class AmemError extends Error {
  constructor(status, code, message) {
    super(message);
    this.name = "AmemError";
    this.status = status;
    this.code = code;
  }
}

export class AmemClient {
  #url;
  #auth;
  #subject;
  #timeout;

  constructor({ apiKey, subject, kind = "user", baseUrl = "https://alprouter.com/api/v1", timeoutMs = 150000 }) {
    const url = new URL(baseUrl);
    if (url.protocol !== "https:" && !(url.protocol === "http:" && ["127.0.0.1", "[::1]", "localhost"].includes(url.hostname)))
      throw new Error("Use HTTPS or a loopback endpoint");
    if (!apiKey || typeof subject !== "string" || !/^[!-~]{1,128}$/.test(subject) || !["user", "agent", "group"].includes(kind))
      throw new Error("Provide credentials and a subject of 1–128 visible ASCII characters");
    if (!Number.isSafeInteger(timeoutMs) || timeoutMs < 1 || timeoutMs > 2147483647)
      throw new RangeError("timeoutMs must be a positive 32-bit integer");
    this.#url = baseUrl.replace(/\/$/, "") + "/memory";
    this.#auth = { authorization: "Bearer " + apiKey };
    this.#subject = { ["x-alprouter-memory-" + kind]: subject };
    this.#timeout = timeoutMs;
  }

  async #request(method, path, { body, projectModel, agentTools, scoped = true, retry = false } = {}) {
    const headers = { ...this.#auth, ...(scoped && this.#subject) };
    if (body !== undefined) headers["content-type"] = "application/json";
    if (agentTools) headers["x-alprouter-amem-audience"] = "agent";
    if (projectModel) headers["x-alprouter-amem-model"] = "project";
    const payload = JSON.stringify(body);
    for (let attempt = 0; ; attempt++) {
      const response = await fetch(this.#url + path, {
        method, headers, body: payload, redirect: "error", signal: AbortSignal.timeout(this.#timeout),
      });
      if (response.ok) return response.status === 204 ? undefined : response.json();
      if (retry && attempt < 2 && (response.status === 429 || response.status >= 500)) {
        const retryAfter = Number(response.headers.get("retry-after"));
        const delay = Math.max(100 * 2 ** attempt, Number.isNaN(retryAfter) ? 0 : retryAfter * 1000);
        if (delay <= this.#timeout) {
          await response.body?.cancel();
          await new Promise(resolve => setTimeout(resolve, delay));
          continue;
        }
      }
      const reason = await response.json().catch(() => null);
      throw new AmemError(response.status, reason?.error?.code ?? "http_error", reason?.error?.message ?? "Amem request failed");
    }
  }

  run(operation, { projectModel = false, agentTools = false } = {}) {
    const retry = reads.has(operation.action) || (operation.action === "export" && Boolean(operation.asOf));
    return this.#request("POST", "/facts", { body: operation, projectModel, agentTools, retry });
  }

  getPreferences() { return this.#request("GET", "/preferences", { retry: true }); }
  putPreferences(body) { return this.#request("PUT", "/preferences", { body }); }
  deletePreferences() { return this.#request("DELETE", "/preferences"); }
  reportSavings(body) { return this.#request("POST", "/savings", { body, scoped: false }); }
  events(query = {}) {
    const params = new URLSearchParams();
    if (query.before !== undefined) params.set("before", query.before);
    if (query.limit !== undefined) params.set("limit", String(query.limit));
    const suffix = params.toString();
    return this.#request("GET", "/events" + (suffix ? "?" + suffix : ""), { scoped: false, retry: true });
  }
  withdraw() { return this.#request("DELETE", "/facts"); }
  withdrawAll() { return this.#request("DELETE", ""); }
  add(input, options) { return this.run({ ...input, action: "add" }, options); }
  import(input, options) { return this.run({ ...input, action: "import" }, options); }
  capture(input, options) { return this.run({ ...input, action: "capture" }, options); }
  extract(input, options) { return this.run({ ...input, action: "extract" }, options); }
  document(input, options) { return this.run({ ...input, action: "document" }, options); }
  answer(input, options) { return this.run({ ...input, action: "answer" }, options); }
  search(input, options) { return this.run({ ...input, action: "search" }, options); }
  traverse(input, options) { return this.run({ ...input, action: "traverse" }, options); }
  get(input, options) { return this.run({ ...input, action: "get" }, options); }
  provenance(input, options) { return this.run({ ...input, action: "provenance" }, options); }
  knowledge(input, options) { return this.run({ ...input, action: "knowledge" }, options); }
  retire(input, options) { return this.run({ ...input, action: "retire" }, options); }
  history(input, options) { return this.run({ ...input, action: "history" }, options); }
  list(input = {}, options) { return this.run({ ...input, action: "list" }, options); }
  configure(input, options) { return this.run({ ...input, action: "configure" }, options); }
  settings(input = {}, options) { return this.run({ ...input, action: "settings" }, options); }
  export(input = {}, options) { return this.run({ ...input, action: "export" }, options); }
  structuredExport(input, options) { return this.run({ ...input, action: "structured_export" }, options); }
  enqueue(input, options) { return this.run({ ...input, action: "enqueue" }, options); }
  job(input, options) { return this.run({ ...input, action: "job" }, options); }
  cancel(input, options) { return this.run({ ...input, action: "cancel" }, options); }
  summary(input = {}, options) { return this.run({ ...input, action: "summary" }, options); }
  profile(input = {}, options) { return this.run({ ...input, action: "profile" }, options); }
  review(input, options) { return this.run({ ...input, action: "review" }, options); }
  forget(input, options) { return this.run({ ...input, action: "forget" }, options); }
  feedback(input, options) { return this.run({ ...input, action: "feedback" }, options); }
  consolidate(input, options) { return this.run({ ...input, action: "consolidate" }, options); }
}
