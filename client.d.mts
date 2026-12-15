// Zod 계약에서 생성. scripts/ai-memory/sdk-types.mjs 참조.

export interface ReviewInputClaimsItem {
  topic: string;
  sentence: string;
}

export interface ReviewInput {
  agent?: string;
  run?: string;
  asOf?: string;
  claims: Array<ReviewInputClaimsItem>;
}

export interface ReviewResultReviewItemEvidence1 {
  topic: string;
  quote: string;
  source: string | null;
  effectiveAt: string;
}

export interface ReviewResultReviewItem {
  index: number;
  status: "supported" | "conflict" | "unverified";
  evidence: ReviewResultReviewItemEvidence1 | null;
}

export interface ReviewResult {
  review: Array<ReviewResultReviewItem>;
}

export interface CaptureInput {
  agent?: string;
  run?: string;
  consent: true;
  eventId: string;
  source: string;
  role: "user" | "assistant";
  content: string;
  /** Opaque SHA-256 session digest. Do not send a raw call ID. */
  conversationId?: string;
  /** Requires conversationId. Omit to assign turns in arrival order. */
  turnIndex?: number;
}

export interface SavedFacts {
  topics: Array<string>;
  inserted: number;
}

export type CaptureResult = SavedFacts;

export interface FactInput {
  topic: string;
  content: string;
  source?: string;
  entities?: Array<string>;
  categories?: Array<string>;
  metadata?: Record<string, string | number | boolean>;
}

export interface AddInput {
  agent?: string;
  run?: string;
  consent: true;
  effectiveAt: string;
  expiresAt?: string;
  facts: Array<FactInput>;
}

export type AddResult = SavedFacts;

export interface ImportRecord {
  text: string;
  topic?: string;
  source?: string;
  entities?: Array<string>;
  categories?: Array<string>;
  metadata?: Record<string, string | number | boolean>;
}

export interface ImportInput {
  agent?: string;
  run?: string;
  consent: true;
  effectiveAt: string;
  expiresAt?: string;
  records: Array<ImportRecord>;
}

export type ImportResult = SavedFacts;

export interface Message {
  role: "user" | "assistant";
  name?: string;
  content: string;
}

export interface ExtractInput {
  agent?: string;
  run?: string;
  consent: true;
  effectiveAt: string;
  expiresAt?: string;
  keepEvidence?: boolean;
  source?: string;
  entities?: Array<string>;
  instructions?: string;
  categories?: Array<string>;
  messages: Array<Message>;
}

export type ExtractResult = SavedFacts;

export interface DocumentInput {
  agent?: string;
  run?: string;
  consent: true;
  effectiveAt: string;
  expiresAt?: string;
  keepEvidence?: boolean;
  source?: string;
  entities?: Array<string>;
  instructions?: string;
  mime: "application/pdf" | "image/png" | "image/jpeg" | "text/plain" | "text/mdx";
  data: string;
  language?: "eng" | "kor" | "eng+kor";
}

export type DocumentResult = SavedFacts;

export interface FilterClause {
  field: string;
  op: "eq" | "ne" | "in" | "nin" | "gt" | "gte" | "lt" | "lte" | "contains" | "icontains" | "exists";
  value: string | number | boolean | Array<string | number | boolean>;
}

export interface InnerFilters {
  all?: Array<FilterClause>;
  any?: Array<FilterClause>;
  none?: Array<FilterClause>;
}

export interface NestedFilters {
  all?: Array<FilterClause | InnerFilters>;
  any?: Array<FilterClause | InnerFilters>;
  none?: Array<FilterClause | InnerFilters>;
}

export interface Filters {
  all?: Array<FilterClause | NestedFilters>;
  any?: Array<FilterClause | NestedFilters>;
  none?: Array<FilterClause | NestedFilters>;
}

export interface AnswerInput {
  agent?: string;
  run?: string;
  asOf?: string;
  filters?: Filters;
  /** Restrict to these topics for one claim. All must be visible, current and agree across at least two recorded origins. */
  evidenceTopics?: Array<string>;
  /** When the question was asked; used to resolve relative dates. asOf explicitly sets the lookup cutoff. */
  referenceTime?: string;
  includeEvidence?: boolean;
  /** Opt in to retrieving the user's original statements behind matching conversation replies. Uses the same evidence token budget. */
  adaptive?: boolean;
  /** Verify a calculation from cited passages. The answer remains verbatim. Missing or ambiguous operands give calculation: null. */
  calculation?: "sum" | "difference" | "compare" | "net" | "elapsed_days" | "count";
  query: string;
  /** Maximum retrieved candidates. Defaults to 200 for calculations or when at least 17 visible records have a conversation ID and turn position, including when other notes share the space, and 5 otherwise. The answer uses up to 7,000 tokens of retrieved evidence and can cite up to 16 passages. */
  limit?: number;
}

export interface Fact {
  topic: string;
  content: string;
  source: string | null;
  entities: Array<string>;
  categories: Array<string>;
  metadata: Record<string, string | number | boolean>;
  sourceTopics: Array<string>;
  effectiveAt: string;
  validUntil: string | null;
  expiresAt: string;
  feedback: -2 | -1 | 0 | 1;
}

export interface CitedAnswerCalculation1OperandsItem {
  topic: string;
  value: number | string;
}

export interface CitedAnswerCalculation1 {
  operation: "sum" | "difference" | "compare" | "net" | "elapsed_days" | "count";
  value: number;
  unit: string;
  operands: Array<CitedAnswerCalculation1OperandsItem>;
}

export interface CitedAnswerDecision {
  status: "proposed" | "accepted" | "revised" | "rejected";
  history: Array<"proposed" | "accepted" | "revised" | "rejected">;
}

export interface CitedAnswerCitationsItem {
  quote: string;
  citation: Fact;
}

export interface CitedAnswerEvidencePrevious1 {
  content: string;
  source: string | null;
  effectiveAt: string;
}

export interface CitedAnswerEvidence {
  quote: string | null;
  previous: CitedAnswerEvidencePrevious1 | null;
}

export interface CitedAnswer {
  answer: string;
  citation: Fact;
  calculation?: CitedAnswerCalculation1 | null;
  /** Latest supported state and chronological steps, one per verbatim quote. A proposal alone does not establish user approval. */
  decision?: CitedAnswerDecision;
  /** Requested fields without unambiguous direct evidence in a partial event answer. */
  unresolvedFields?: Array<"due" | "inspection" | "penalty" | "amount">;
  citations?: Array<CitedAnswerCitationsItem>;
  evidence?: CitedAnswerEvidence;
}

export interface EmptyAnswer {
  answer: null;
  citation: null;
  calculation?: null;
  evidence?: null;
}

export type AnswerResult = CitedAnswer | EmptyAnswer;

export interface SearchInput {
  agent?: string;
  run?: string;
  asOf?: string;
  filters?: Filters;
  /** Restrict to these topics for one claim. All must be visible, current and agree across at least two recorded origins. */
  evidenceTopics?: Array<string>;
  /** When the question was asked; used to resolve relative dates. asOf explicitly sets the lookup cutoff. */
  referenceTime?: string;
  query: string;
  /** 검색 결과 수는 1~200개이며 기본값은 5개입니다. */
  limit?: number;
  /** Review more evidence for comparisons and related turns without increasing the returned limit or calling a reranking model. */
  adaptive?: boolean;
  /** Optional o200k_base token limit for the serialized context array. Full results are preserved. */
  contextTokenBudget?: number;
  /** Use request-local references for opaque topics in context. contextTopics maps them back to original result topics. When enabled, contextTokenBudget defaults to 7,000 tokens. */
  compactContext?: boolean;
  threshold?: number;
  graph?: boolean;
  decay?: boolean;
  /** 후보가 2개 이상이면 상위 32개까지 한 번 재정렬합니다. 이때 limit이 32 이하면 모델이 고른 항목만 반환합니다. 33 이상이면 선택된 항목 뒤에 나머지를 기존 순서로 붙입니다. 점수는 검색 당시 값입니다. */
  rerank?: boolean;
}

export interface ScoredFact {
  topic: string;
  content: string;
  source: string | null;
  entities: Array<string>;
  categories: Array<string>;
  metadata: Record<string, string | number | boolean>;
  sourceTopics: Array<string>;
  effectiveAt: string;
  validUntil: string | null;
  expiresAt: string;
  feedback: -2 | -1 | 0 | 1;
  score: number;
}

export interface SearchResultContextItem {
  topic: string;
  content: string;
  effectiveAt: string;
}

export interface SearchResult {
  results: Array<ScoredFact>;
  context?: Array<SearchResultContextItem>;
  contextTopics?: Record<string, string>;
}

export interface TraverseInput {
  agent?: string;
  run?: string;
  asOf?: string;
  filters?: Filters;
  entity: string;
  hops?: number;
  limit?: number;
}

export interface TraversalStep {
  hop: number;
  fact: Fact;
}

export interface TraverseResult {
  results: Array<TraversalStep>;
}

export interface ProvenanceInputMatch1 {
  source: string;
}

export interface ProvenanceInputMatch2 {
  entity: string;
}

export interface ProvenanceInputPeriod1 {
  field: "effectiveAt";
  since?: string;
  before?: string;
}

export interface ProvenanceInputPeriod2 {
  field: "mentionedDate";
  since?: string;
  before?: string;
}

export interface ProvenanceInputCursor {
  effectiveAt: string;
  topic: string;
}

export interface ProvenanceInput {
  agent?: string;
  run?: string;
  match: ProvenanceInputMatch1 | ProvenanceInputMatch2;
  period?: ProvenanceInputPeriod1 | ProvenanceInputPeriod2;
  cursor?: ProvenanceInputCursor;
  limit?: number;
  includeEvidence?: boolean;
}

export interface ProvenanceResultResultsItem {
  topic: string;
  content: string;
  source: string | null;
  entities: Array<string>;
  effectiveAt: string;
  validUntil: string | null;
  quote?: string | null;
  matchedDates?: Array<string>;
}

export interface ProvenanceResult {
  results: Array<ProvenanceResultResultsItem>;
  next: ProvenanceInputCursor | null;
}

export interface GetInput {
  agent?: string;
  run?: string;
  asOf?: string;
  filters?: Filters;
  topic: string;
}

export interface GetResult {
  fact: Fact | null;
}

export interface KnowledgeInputMatch1 {
  /** One stable topic per observation of the same fact. */
  topics: Array<string>;
}

export interface KnowledgeInputMatch2 {
  /** An exact shared label for one claim. Up to 32 active topics. */
  entity: string;
}

export interface KnowledgeInput {
  agent?: string;
  run?: string;
  asOf?: string;
  match: KnowledgeInputMatch1 | KnowledgeInputMatch2;
  /** Maximum earlier versions per topic. */
  historyLimit?: number;
}

export interface KnowledgeResultEvidenceItem {
  topic: string;
  content: string;
  source: string | null;
  effectiveAt: string;
  validUntil: string | null;
  expiresAt: string;
}

export interface KnowledgeResult {
  asOf: string;
  status: "corroborated" | "single_source" | "conflict" | "ambiguous" | "incomplete" | "unavailable";
  value: string | null;
  origins: number;
  evidence: Array<KnowledgeResultEvidenceItem>;
  history: Array<KnowledgeResultEvidenceItem>;
  truncated: boolean;
}

export interface RetireInput {
  agent?: string;
  run?: string;
  consent: true;
  topic: string;
  /** The exact active version to end at server time. Earlier versions stay in history. */
  effectiveAt: string;
}

export interface RetireResult {
  topic: string;
  effectiveAt: string;
  validUntil: string;
}

export interface HistoryInput {
  agent?: string;
  run?: string;
  topic: string;
  before?: string;
  limit?: number;
}

export interface HistoryResult {
  results: Array<Fact>;
  next: string | null;
}

export interface ListInput {
  agent?: string;
  run?: string;
  asOf?: string;
  filters?: Filters;
  after?: string;
  limit?: number;
}

export interface ListResult {
  results: Array<Fact>;
  next: string | null;
}

export interface ConfigureInput {
  agent?: string;
  run?: string;
  consent: true;
  instructions?: string;
  categories?: Array<string>;
  decay?: boolean;
  /** Amem Weave. Periodically group related memories. */
  weave?: boolean;
}

export interface ConfigureResult {
  configured: true;
}

export interface SettingsInput {
  agent?: string;
  run?: string;
}

export interface NamespaceSettings {
  instructions: string;
  categories: Array<string>;
  decay: boolean;
  weave: boolean;
}

export interface SettingsResult {
  settings: NamespaceSettings;
}

export interface ExportInput {
  agent?: string;
  run?: string;
  asOf?: string;
  filters?: Filters;
  after?: string;
  snapshot?: string;
  limit?: number;
  columns?: Record<string, string>;
}

export interface ExportResult {
  data: Array<Fact | Record<string, string | number | boolean | null | Array<string> | Record<string, string | number | boolean>>>;
  snapshot: string;
  asOf: string;
  next: string | null;
}

export interface StructuredExportInput {
  agent?: string;
  run?: string;
  asOf?: string;
  filters?: Filters;
  instructions?: string;
  schema: Record<string, unknown>;
  limit?: number;
}

export interface StructuredExportResult {
  data: string | number | boolean | null | Array<unknown> | Record<string, unknown>;
  topics: Array<string>;
  truncated: boolean;
}

export interface QueuedExtract {
  action: "extract";
  agent?: string;
  run?: string;
  consent: true;
  effectiveAt: string;
  expiresAt?: string;
  keepEvidence?: boolean;
  source?: string;
  entities?: Array<string>;
  instructions?: string;
  categories?: Array<string>;
  messages: Array<Message>;
}

export interface QueuedDocument {
  action: "document";
  agent?: string;
  run?: string;
  consent: true;
  effectiveAt: string;
  expiresAt?: string;
  keepEvidence?: boolean;
  source?: string;
  entities?: Array<string>;
  instructions?: string;
  mime: "application/pdf" | "image/png" | "image/jpeg" | "text/plain" | "text/mdx";
  data: string;
  language?: "eng" | "kor" | "eng+kor";
}

export interface QueuedStructuredExport {
  action: "structured_export";
  agent?: string;
  run?: string;
  asOf?: string;
  filters?: Filters;
  instructions?: string;
  schema: Record<string, unknown>;
  limit?: number;
}

export interface QueuedExport {
  action: "export";
  agent?: string;
  run?: string;
  asOf?: string;
  filters?: Filters;
  columns?: Record<string, string>;
}

export interface QueuedReview {
  action: "review";
  agent?: string;
  run?: string;
  asOf?: string;
  claims: Array<ReviewInputClaimsItem>;
  consent: true;
}

export interface EnqueueInput {
  operation: QueuedExtract | QueuedDocument | QueuedStructuredExport | QueuedExport | QueuedReview;
}

export interface EnqueueResult {
  id: string;
  state: "queued";
  expiresAt: string;
}

export interface JobInput {
  id: string;
}

export interface StaleJob {
  state: "stale";
  error: "memory_changed";
}

export interface PendingJob {
  state: "queued" | "running";
  result: null;
  error: null;
  expiresAt: string;
}

export interface JobWriteResult {
  inserted: number;
}

export interface JobExportResult {
  data: Array<Fact | Record<string, string | number | boolean | null | Array<string> | Record<string, string | number | boolean>>>;
  asOf: string;
}

export interface CompletedJob {
  state: "done";
  result: JobWriteResult | StructuredExportResult | JobExportResult | ReviewResult;
  error: null;
  expiresAt: string;
}

export interface FailedJob {
  state: "failed";
  result: null;
  error: string;
  expiresAt: string;
}

export type JobResult = StaleJob | PendingJob | CompletedJob | FailedJob;

export type CancelInput = JobInput;

export interface CancelResult {
  cancelled: true;
}

export interface SummaryInput {
  agent?: string;
  run?: string;
  asOf?: string;
  filters?: Filters;
  limit?: number;
  instructions?: string;
}

export interface SummaryResult {
  summary: string | null;
  topics: Array<string>;
  truncated: boolean;
}

export interface ProfileInput {
  agent?: string;
  run?: string;
  asOf?: string;
  filters?: Filters;
}

export interface ProfileResult {
  facts: Array<Fact>;
  categories: Record<string, Array<string>>;
  summaries: Array<Fact>;
}

export interface ForgetInput {
  agent?: string;
  run?: string;
  topics: Array<string>;
  preview?: boolean;
  ifMatch?: string;
}

export interface ForgetResult1 {
  updated: true;
}

export interface ForgetResult2 {
  updated: false;
  versions: number;
  derivedVersions: number;
  jobs: number;
  confirmation: string;
}

export type ForgetResult = ForgetResult1 | ForgetResult2;

export interface FeedbackInput {
  agent?: string;
  run?: string;
  topic: string;
  effectiveAt: string;
  rating: -2 | -1 | 0 | 1;
}

export type FeedbackResult = ForgetResult1;

export interface ConsolidateInput {
  agent?: string;
  run?: string;
  consent: true;
  effectiveAt: string;
  expiresAt?: string;
  instructions?: string;
  topics: Array<string>;
  target: string;
}

export type ConsolidateResult = SavedFacts;

export interface Preferences {
  language?: "ko" | "en" | "ja";
  pressureUnit?: "bar" | "kPa" | "psi";
  answerFormat?: "checklist" | "paragraph" | "table";
}

export interface PutPreferencesInput {
  consent: true;
  preferences: Preferences;
}

export interface SavedPreferences {
  preferences: Preferences;
  expiresAt: string;
}

export interface EmptyPreferences {
  preferences: null;
  expiresAt: null;
}

export type PreferencesResult = SavedPreferences | EmptyPreferences;

export interface SavingsInput {
  requestId: string;
  beforeTokens: number;
  afterTokens: number;
  inputUsdPerMillion?: number;
}

export interface EventsQuery {
  before?: string;
  limit?: number;
}

export interface ProjectEvent {
  id: string;
  type: string;
  createdAt: string;
}

export interface EventsResult {
  events: Array<ProjectEvent>;
  next: string | null;
}

export interface ActionInput {
  "review": ReviewInput;
  "capture": CaptureInput;
  "add": AddInput;
  "import": ImportInput;
  "extract": ExtractInput;
  "document": DocumentInput;
  "answer": AnswerInput;
  "search": SearchInput;
  "traverse": TraverseInput;
  "provenance": ProvenanceInput;
  "get": GetInput;
  "knowledge": KnowledgeInput;
  "retire": RetireInput;
  "history": HistoryInput;
  "list": ListInput;
  "configure": ConfigureInput;
  "settings": SettingsInput;
  "export": ExportInput;
  "structured_export": StructuredExportInput;
  "enqueue": EnqueueInput;
  "job": JobInput;
  "cancel": CancelInput;
  "summary": SummaryInput;
  "profile": ProfileInput;
  "forget": ForgetInput;
  "feedback": FeedbackInput;
  "consolidate": ConsolidateInput;
}

export interface ActionResult {
  "review": ReviewResult;
  "capture": CaptureResult;
  "add": AddResult;
  "import": ImportResult;
  "extract": ExtractResult;
  "document": DocumentResult;
  "answer": AnswerResult;
  "search": SearchResult;
  "traverse": TraverseResult;
  "provenance": ProvenanceResult;
  "get": GetResult;
  "knowledge": KnowledgeResult;
  "retire": RetireResult;
  "history": HistoryResult;
  "list": ListResult;
  "configure": ConfigureResult;
  "settings": SettingsResult;
  "export": ExportResult;
  "structured_export": StructuredExportResult;
  "enqueue": EnqueueResult;
  "job": JobResult;
  "cancel": CancelResult;
  "summary": SummaryResult;
  "profile": ProfileResult;
  "forget": ForgetResult;
  "feedback": FeedbackResult;
  "consolidate": ConsolidateResult;
}

export type MemoryOperation = { [A in keyof ActionInput]: ActionInput[A] & { action: A } }[keyof ActionInput];
export type MemorySubject = "user" | "group" | "agent";
export interface AmemClientOptions {
  apiKey: string;
  subject: string;
  kind?: MemorySubject;
  baseUrl?: string;
  timeoutMs?: number;
}
export interface RunOptions { projectModel?: boolean; agentTools?: boolean }
export declare class AmemError extends Error {
  constructor(status: number, code: string, message: string);
  status: number;
  code: string;
}
export declare class AmemClient {
  constructor(options: AmemClientOptions);
  run<O extends MemoryOperation>(operation: O, options?: RunOptions): Promise<ActionResult[O["action"]]>;
  run<Result>(operation: MemoryOperation, options?: RunOptions): Promise<Result>;
  review(input: ReviewInput, options?: RunOptions): Promise<ReviewResult>;
  capture(input: CaptureInput, options?: RunOptions): Promise<CaptureResult>;
  add(input: AddInput, options?: RunOptions): Promise<AddResult>;
  import(input: ImportInput, options?: RunOptions): Promise<ImportResult>;
  extract(input: ExtractInput, options?: RunOptions): Promise<ExtractResult>;
  document(input: DocumentInput, options?: RunOptions): Promise<DocumentResult>;
  answer(input: AnswerInput, options?: RunOptions): Promise<AnswerResult>;
  search(input: SearchInput, options?: RunOptions): Promise<SearchResult>;
  traverse(input: TraverseInput, options?: RunOptions): Promise<TraverseResult>;
  provenance(input: ProvenanceInput, options?: RunOptions): Promise<ProvenanceResult>;
  get(input: GetInput, options?: RunOptions): Promise<GetResult>;
  knowledge(input: KnowledgeInput, options?: RunOptions): Promise<KnowledgeResult>;
  retire(input: RetireInput, options?: RunOptions): Promise<RetireResult>;
  history(input: HistoryInput, options?: RunOptions): Promise<HistoryResult>;
  list(input?: ListInput, options?: RunOptions): Promise<ListResult>;
  configure(input: ConfigureInput, options?: RunOptions): Promise<ConfigureResult>;
  settings(input?: SettingsInput, options?: RunOptions): Promise<SettingsResult>;
  export(input?: ExportInput, options?: RunOptions): Promise<ExportResult>;
  structuredExport(input: StructuredExportInput, options?: RunOptions): Promise<StructuredExportResult>;
  enqueue(input: EnqueueInput, options?: RunOptions): Promise<EnqueueResult>;
  job(input: JobInput, options?: RunOptions): Promise<JobResult>;
  cancel(input: CancelInput, options?: RunOptions): Promise<CancelResult>;
  summary(input?: SummaryInput, options?: RunOptions): Promise<SummaryResult>;
  profile(input?: ProfileInput, options?: RunOptions): Promise<ProfileResult>;
  forget(input: ForgetInput, options?: RunOptions): Promise<ForgetResult>;
  feedback(input: FeedbackInput, options?: RunOptions): Promise<FeedbackResult>;
  consolidate(input: ConsolidateInput, options?: RunOptions): Promise<ConsolidateResult>;
  getPreferences(): Promise<PreferencesResult>;
  putPreferences(input: PutPreferencesInput): Promise<void>;
  deletePreferences(): Promise<void>;
  reportSavings(input: SavingsInput): Promise<void>;
  events(input?: EventsQuery): Promise<EventsResult>;
  withdraw(): Promise<void>;
  withdrawAll(): Promise<void>;
}
