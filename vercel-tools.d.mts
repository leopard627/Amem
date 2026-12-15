import type { Tool } from "ai";
import type { AddResult, AmemClient, ForgetResult, GetInput, GetResult, SearchInput, SearchResult } from "./client.mjs";

interface ReadTools {
  search_memory: Tool<Pick<SearchInput, "query" | "asOf" | "limit" | "evidenceTopics">, SearchResult>;
  read_memory: Tool<Pick<GetInput, "topic" | "asOf">, GetResult>;
}
interface WriteTools {
  remember_fact: Tool<{ topic: string; content: string; effectiveAt: string }, AddResult>;
  preview_forget: Tool<{ topic: string }, Extract<ForgetResult, { updated: false }>>;
}
export declare function amemTools(client: AmemClient, options: { allowWrite: true }): ReadTools & WriteTools;
export declare function amemTools(client: AmemClient, options?: { allowWrite?: false }): ReadTools;
export declare function amemTools(client: AmemClient, options: { allowWrite?: boolean }): ReadTools & Partial<WriteTools>;
