import { tool } from "ai";
import { z } from "zod";

/** Pass a server-side Amem client constructed for the authenticated subject. */
export function amemTools(client, { allowWrite = false } = {}) {
  const asOf = z.string().datetime({ offset: true }).optional();
  const topic = z.string().min(1).max(96);
  const tools = {
    search_memory: tool({
      description: "Search this subject's memories.",
      inputSchema: z.object({ query: z.string().min(1).max(2048), asOf, limit: z.int().min(1).max(200).optional(),
        evidenceTopics: z.array(topic).min(2).max(32).optional() }),
      execute: async ({ query, asOf, limit, evidenceTopics }) =>
        client.search({ query, asOf, limit, adaptive: true, ...(evidenceTopics ? { evidenceTopics } : {}) }, { agentTools: true }),
    }),
    read_memory: tool({
      description: "Get a current or past fact.",
      inputSchema: z.object({ topic, asOf }),
      execute: async ({ topic, asOf }) => client.get({ topic, asOf }, { agentTools: true }),
    }),
  };
  if (allowWrite) {
    tools.remember_fact = tool({
      description: "Save a consented fact and when it became effective.",
      inputSchema: z.object({
        topic,
        content: z.string().min(1).max(2048),
        effectiveAt: z.string().datetime({ offset: true }),
      }),
      execute: async ({ topic, content, effectiveAt }) =>
        client.add({ consent: true, effectiveAt, facts: [{ topic, content, categories: ["agent"] }] }, { agentTools: true }),
    });
    tools.preview_forget = tool({
      description: "Preview the affected records without deleting them.",
      inputSchema: z.object({ topic }),
      execute: async ({ topic }) => client.forget({ topics: [topic], preview: true }, { agentTools: true }),
    });
  }
  return tools;
}
