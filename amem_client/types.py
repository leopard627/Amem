"""Zod 계약에서 생성. scripts/ai-memory/sdk-types.mjs 참조."""

from typing import Literal, TypedDict

class ReviewInputClaimsItem(TypedDict):
    topic: str
    sentence: str

class _ReviewInput(TypedDict):
    claims: list[ReviewInputClaimsItem]

class ReviewInput(_ReviewInput, total=False):
    agent: str
    run: str
    asOf: str

class ReviewResultReviewItemEvidence1(TypedDict):
    topic: str
    quote: str
    source: str | None
    effectiveAt: str

class ReviewResultReviewItem(TypedDict):
    index: int
    status: Literal["supported", "conflict", "unverified"]
    evidence: ReviewResultReviewItemEvidence1 | None

class ReviewResult(TypedDict):
    review: list[ReviewResultReviewItem]

class ReviewOperation(ReviewInput):
    action: Literal["review"]

class _CaptureInput(TypedDict):
    consent: Literal[True]
    eventId: str
    source: str
    role: Literal["user", "assistant"]
    content: str

class CaptureInput(_CaptureInput, total=False):
    agent: str
    run: str
    # Opaque SHA-256 session digest. Do not send a raw call ID.
    conversationId: str
    # Requires conversationId. Omit to assign turns in arrival order.
    turnIndex: int

class SavedFacts(TypedDict):
    topics: list[str]
    inserted: int

CaptureResult = SavedFacts

class CaptureOperation(CaptureInput):
    action: Literal["capture"]

class _FactInput(TypedDict):
    topic: str
    content: str

class FactInput(_FactInput, total=False):
    source: str
    entities: list[str]
    categories: list[str]
    metadata: dict[str, str | float | bool]

class _AddInput(TypedDict):
    consent: Literal[True]
    effectiveAt: str
    facts: list[FactInput]

class AddInput(_AddInput, total=False):
    agent: str
    run: str
    expiresAt: str

AddResult = SavedFacts

class AddOperation(AddInput):
    action: Literal["add"]

class _ImportRecord(TypedDict):
    text: str

class ImportRecord(_ImportRecord, total=False):
    topic: str
    source: str
    entities: list[str]
    categories: list[str]
    metadata: dict[str, str | float | bool]

class _ImportInput(TypedDict):
    consent: Literal[True]
    effectiveAt: str
    records: list[ImportRecord]

class ImportInput(_ImportInput, total=False):
    agent: str
    run: str
    expiresAt: str

ImportResult = SavedFacts

class ImportOperation(ImportInput):
    action: Literal["import"]

class _Message(TypedDict):
    role: Literal["user", "assistant"]
    content: str

class Message(_Message, total=False):
    name: str

class _ExtractInput(TypedDict):
    consent: Literal[True]
    effectiveAt: str
    messages: list[Message]

class ExtractInput(_ExtractInput, total=False):
    agent: str
    run: str
    expiresAt: str
    keepEvidence: bool
    source: str
    entities: list[str]
    instructions: str
    categories: list[str]

ExtractResult = SavedFacts

class ExtractOperation(ExtractInput):
    action: Literal["extract"]

class _DocumentInput(TypedDict):
    consent: Literal[True]
    effectiveAt: str
    mime: Literal["application/pdf", "image/png", "image/jpeg", "text/plain", "text/mdx"]
    data: str

class DocumentInput(_DocumentInput, total=False):
    agent: str
    run: str
    expiresAt: str
    keepEvidence: bool
    source: str
    entities: list[str]
    instructions: str
    language: Literal["eng", "kor", "eng+kor"]

DocumentResult = SavedFacts

class DocumentOperation(DocumentInput):
    action: Literal["document"]

class FilterClause(TypedDict):
    field: str
    op: Literal["eq", "ne", "in", "nin", "gt", "gte", "lt", "lte", "contains", "icontains", "exists"]
    value: str | float | bool | list[str | float | bool]

class InnerFilters(TypedDict, total=False):
    all: list[FilterClause]
    any: list[FilterClause]
    none: list[FilterClause]

class NestedFilters(TypedDict, total=False):
    all: list[FilterClause | InnerFilters]
    any: list[FilterClause | InnerFilters]
    none: list[FilterClause | InnerFilters]

class Filters(TypedDict, total=False):
    all: list[FilterClause | NestedFilters]
    any: list[FilterClause | NestedFilters]
    none: list[FilterClause | NestedFilters]

class _AnswerInput(TypedDict):
    query: str

class AnswerInput(_AnswerInput, total=False):
    agent: str
    run: str
    asOf: str
    filters: Filters
    # Restrict to these topics for one claim. All must be visible, current and agree across at least two recorded origins.
    evidenceTopics: list[str]
    # When the question was asked; used to resolve relative dates. asOf explicitly sets the lookup cutoff.
    referenceTime: str
    includeEvidence: bool
    # Opt in to retrieving the user's original statements behind matching conversation replies. Uses the same evidence token budget.
    adaptive: bool
    # Verify a calculation from cited passages. The answer remains verbatim. Missing or ambiguous operands give calculation: null.
    calculation: Literal["sum", "difference", "compare", "net", "elapsed_days", "count"]
    # Maximum retrieved candidates. Defaults to 200 for calculations or when at least 17 visible records have a conversation ID and turn position, including when other notes share the space, and 5 otherwise. The answer uses up to 7,000 tokens of retrieved evidence and can cite up to 16 passages.
    limit: int

class Fact(TypedDict):
    topic: str
    content: str
    source: str | None
    entities: list[str]
    categories: list[str]
    metadata: dict[str, str | float | bool]
    sourceTopics: list[str]
    effectiveAt: str
    validUntil: str | None
    expiresAt: str
    feedback: Literal[-2] | Literal[-1] | Literal[0] | Literal[1]

class CitedAnswerCalculation1OperandsItem(TypedDict):
    topic: str
    value: float | str

class CitedAnswerCalculation1(TypedDict):
    operation: Literal["sum", "difference", "compare", "net", "elapsed_days", "count"]
    value: float
    unit: str
    operands: list[CitedAnswerCalculation1OperandsItem]

class CitedAnswerDecision(TypedDict):
    status: Literal["proposed", "accepted", "revised", "rejected"]
    history: list[Literal["proposed", "accepted", "revised", "rejected"]]

class CitedAnswerCitationsItem(TypedDict):
    quote: str
    citation: Fact

class CitedAnswerEvidencePrevious1(TypedDict):
    content: str
    source: str | None
    effectiveAt: str

class CitedAnswerEvidence(TypedDict):
    quote: str | None
    previous: CitedAnswerEvidencePrevious1 | None

class _CitedAnswer(TypedDict):
    answer: str
    citation: Fact

class CitedAnswer(_CitedAnswer, total=False):
    calculation: CitedAnswerCalculation1 | None
    # Latest supported state and chronological steps, one per verbatim quote. A proposal alone does not establish user approval.
    decision: CitedAnswerDecision
    # Requested fields without unambiguous direct evidence in a partial event answer.
    unresolvedFields: list[Literal["due", "inspection", "penalty", "amount"]]
    citations: list[CitedAnswerCitationsItem]
    evidence: CitedAnswerEvidence

class _EmptyAnswer(TypedDict):
    answer: None
    citation: None

class EmptyAnswer(_EmptyAnswer, total=False):
    calculation: None
    evidence: None

AnswerResult = CitedAnswer | EmptyAnswer

class AnswerOperation(AnswerInput):
    action: Literal["answer"]

class _SearchInput(TypedDict):
    query: str

class SearchInput(_SearchInput, total=False):
    agent: str
    run: str
    asOf: str
    filters: Filters
    # Restrict to these topics for one claim. All must be visible, current and agree across at least two recorded origins.
    evidenceTopics: list[str]
    # When the question was asked; used to resolve relative dates. asOf explicitly sets the lookup cutoff.
    referenceTime: str
    # 검색 결과 수는 1~200개이며 기본값은 5개입니다.
    limit: int
    # Review more evidence for comparisons and related turns without increasing the returned limit or calling a reranking model.
    adaptive: bool
    # Optional o200k_base token limit for the serialized context array. Full results are preserved.
    contextTokenBudget: int
    # Use request-local references for opaque topics in context. contextTopics maps them back to original result topics. When enabled, contextTokenBudget defaults to 7,000 tokens.
    compactContext: bool
    threshold: float
    graph: bool
    decay: bool
    # 후보가 2개 이상이면 상위 32개까지 한 번 재정렬합니다. 이때 limit이 32 이하면 모델이 고른 항목만 반환합니다. 33 이상이면 선택된 항목 뒤에 나머지를 기존 순서로 붙입니다. 점수는 검색 당시 값입니다.
    rerank: bool

class ScoredFact(TypedDict):
    topic: str
    content: str
    source: str | None
    entities: list[str]
    categories: list[str]
    metadata: dict[str, str | float | bool]
    sourceTopics: list[str]
    effectiveAt: str
    validUntil: str | None
    expiresAt: str
    feedback: Literal[-2] | Literal[-1] | Literal[0] | Literal[1]
    score: float

class SearchResultContextItem(TypedDict):
    topic: str
    content: str
    effectiveAt: str

class _SearchResult(TypedDict):
    results: list[ScoredFact]

class SearchResult(_SearchResult, total=False):
    context: list[SearchResultContextItem]
    contextTopics: dict[str, str]

class SearchOperation(SearchInput):
    action: Literal["search"]

class _TraverseInput(TypedDict):
    entity: str

class TraverseInput(_TraverseInput, total=False):
    agent: str
    run: str
    asOf: str
    filters: Filters
    hops: int
    limit: int

class TraversalStep(TypedDict):
    hop: int
    fact: Fact

class TraverseResult(TypedDict):
    results: list[TraversalStep]

class TraverseOperation(TraverseInput):
    action: Literal["traverse"]

class ProvenanceInputMatch1(TypedDict):
    source: str

class ProvenanceInputMatch2(TypedDict):
    entity: str

class _ProvenanceInputPeriod1(TypedDict):
    field: Literal["effectiveAt"]

class ProvenanceInputPeriod1(_ProvenanceInputPeriod1, total=False):
    since: str
    before: str

class _ProvenanceInputPeriod2(TypedDict):
    field: Literal["mentionedDate"]

class ProvenanceInputPeriod2(_ProvenanceInputPeriod2, total=False):
    since: str
    before: str

class ProvenanceInputCursor(TypedDict):
    effectiveAt: str
    topic: str

class _ProvenanceInput(TypedDict):
    match: ProvenanceInputMatch1 | ProvenanceInputMatch2

class ProvenanceInput(_ProvenanceInput, total=False):
    agent: str
    run: str
    period: ProvenanceInputPeriod1 | ProvenanceInputPeriod2
    cursor: ProvenanceInputCursor
    limit: int
    includeEvidence: bool

class _ProvenanceResultResultsItem(TypedDict):
    topic: str
    content: str
    source: str | None
    entities: list[str]
    effectiveAt: str
    validUntil: str | None

class ProvenanceResultResultsItem(_ProvenanceResultResultsItem, total=False):
    quote: str | None
    matchedDates: list[str]

class ProvenanceResult(TypedDict):
    results: list[ProvenanceResultResultsItem]
    next: ProvenanceInputCursor | None

class ProvenanceOperation(ProvenanceInput):
    action: Literal["provenance"]

class _GetInput(TypedDict):
    topic: str

class GetInput(_GetInput, total=False):
    agent: str
    run: str
    asOf: str
    filters: Filters

class GetResult(TypedDict):
    fact: Fact | None

class GetOperation(GetInput):
    action: Literal["get"]

class KnowledgeInputMatch1(TypedDict):
    # One stable topic per observation of the same fact.
    topics: list[str]

class KnowledgeInputMatch2(TypedDict):
    # An exact shared label for one claim. Up to 32 active topics.
    entity: str

class _KnowledgeInput(TypedDict):
    match: KnowledgeInputMatch1 | KnowledgeInputMatch2

class KnowledgeInput(_KnowledgeInput, total=False):
    agent: str
    run: str
    asOf: str
    # Maximum earlier versions per topic.
    historyLimit: int

class KnowledgeResultEvidenceItem(TypedDict):
    topic: str
    content: str
    source: str | None
    effectiveAt: str
    validUntil: str | None
    expiresAt: str

class KnowledgeResult(TypedDict):
    asOf: str
    status: Literal["corroborated", "single_source", "conflict", "ambiguous", "incomplete", "unavailable"]
    value: str | None
    origins: int
    evidence: list[KnowledgeResultEvidenceItem]
    history: list[KnowledgeResultEvidenceItem]
    truncated: bool

class KnowledgeOperation(KnowledgeInput):
    action: Literal["knowledge"]

class _RetireInput(TypedDict):
    consent: Literal[True]
    topic: str
    # The exact active version to end at server time. Earlier versions stay in history.
    effectiveAt: str

class RetireInput(_RetireInput, total=False):
    agent: str
    run: str

class RetireResult(TypedDict):
    topic: str
    effectiveAt: str
    validUntil: str

class RetireOperation(RetireInput):
    action: Literal["retire"]

class _HistoryInput(TypedDict):
    topic: str

class HistoryInput(_HistoryInput, total=False):
    agent: str
    run: str
    before: str
    limit: int

class HistoryResult(TypedDict):
    results: list[Fact]
    next: str | None

class HistoryOperation(HistoryInput):
    action: Literal["history"]

class ListInput(TypedDict, total=False):
    agent: str
    run: str
    asOf: str
    filters: Filters
    after: str
    limit: int

class ListResult(TypedDict):
    results: list[Fact]
    next: str | None

class ListOperation(ListInput):
    action: Literal["list"]

class _ConfigureInput(TypedDict):
    consent: Literal[True]

class ConfigureInput(_ConfigureInput, total=False):
    agent: str
    run: str
    instructions: str
    categories: list[str]
    decay: bool
    # Amem Weave. Periodically group related memories.
    weave: bool

class ConfigureResult(TypedDict):
    configured: Literal[True]

class ConfigureOperation(ConfigureInput):
    action: Literal["configure"]

class SettingsInput(TypedDict, total=False):
    agent: str
    run: str

class NamespaceSettings(TypedDict):
    instructions: str
    categories: list[str]
    decay: bool
    weave: bool

class SettingsResult(TypedDict):
    settings: NamespaceSettings

class SettingsOperation(SettingsInput):
    action: Literal["settings"]

class ExportInput(TypedDict, total=False):
    agent: str
    run: str
    asOf: str
    filters: Filters
    after: str
    snapshot: str
    limit: int
    columns: dict[str, str]

class ExportResult(TypedDict):
    data: list[Fact | dict[str, str | float | bool | None | list[str] | dict[str, str | float | bool]]]
    snapshot: str
    asOf: str
    next: str | None

class ExportOperation(ExportInput):
    action: Literal["export"]

class _StructuredExportInput(TypedDict):
    schema: dict[str, object]

class StructuredExportInput(_StructuredExportInput, total=False):
    agent: str
    run: str
    asOf: str
    filters: Filters
    instructions: str
    limit: int

class StructuredExportResult(TypedDict):
    data: str | float | bool | None | list[object] | dict[str, object]
    topics: list[str]
    truncated: bool

class StructuredExportOperation(StructuredExportInput):
    action: Literal["structured_export"]

class _QueuedExtract(TypedDict):
    action: Literal["extract"]
    consent: Literal[True]
    effectiveAt: str
    messages: list[Message]

class QueuedExtract(_QueuedExtract, total=False):
    agent: str
    run: str
    expiresAt: str
    keepEvidence: bool
    source: str
    entities: list[str]
    instructions: str
    categories: list[str]

class _QueuedDocument(TypedDict):
    action: Literal["document"]
    consent: Literal[True]
    effectiveAt: str
    mime: Literal["application/pdf", "image/png", "image/jpeg", "text/plain", "text/mdx"]
    data: str

class QueuedDocument(_QueuedDocument, total=False):
    agent: str
    run: str
    expiresAt: str
    keepEvidence: bool
    source: str
    entities: list[str]
    instructions: str
    language: Literal["eng", "kor", "eng+kor"]

class _QueuedStructuredExport(TypedDict):
    action: Literal["structured_export"]
    schema: dict[str, object]

class QueuedStructuredExport(_QueuedStructuredExport, total=False):
    agent: str
    run: str
    asOf: str
    filters: Filters
    instructions: str
    limit: int

class _QueuedExport(TypedDict):
    action: Literal["export"]

class QueuedExport(_QueuedExport, total=False):
    agent: str
    run: str
    asOf: str
    filters: Filters
    columns: dict[str, str]

class _QueuedReview(TypedDict):
    action: Literal["review"]
    claims: list[ReviewInputClaimsItem]
    consent: Literal[True]

class QueuedReview(_QueuedReview, total=False):
    agent: str
    run: str
    asOf: str

class EnqueueInput(TypedDict):
    operation: QueuedExtract | QueuedDocument | QueuedStructuredExport | QueuedExport | QueuedReview

class EnqueueResult(TypedDict):
    id: str
    state: Literal["queued"]
    expiresAt: str

class EnqueueOperation(EnqueueInput):
    action: Literal["enqueue"]

class JobInput(TypedDict):
    id: str

class StaleJob(TypedDict):
    state: Literal["stale"]
    error: Literal["memory_changed"]

class PendingJob(TypedDict):
    state: Literal["queued", "running"]
    result: None
    error: None
    expiresAt: str

class JobWriteResult(TypedDict):
    inserted: int

class JobExportResult(TypedDict):
    data: list[Fact | dict[str, str | float | bool | None | list[str] | dict[str, str | float | bool]]]
    asOf: str

class CompletedJob(TypedDict):
    state: Literal["done"]
    result: JobWriteResult | StructuredExportResult | JobExportResult | ReviewResult
    error: None
    expiresAt: str

class FailedJob(TypedDict):
    state: Literal["failed"]
    result: None
    error: str
    expiresAt: str

JobResult = StaleJob | PendingJob | CompletedJob | FailedJob

class JobOperation(JobInput):
    action: Literal["job"]

CancelInput = JobInput

class CancelResult(TypedDict):
    cancelled: Literal[True]

class CancelOperation(CancelInput):
    action: Literal["cancel"]

class SummaryInput(TypedDict, total=False):
    agent: str
    run: str
    asOf: str
    filters: Filters
    limit: int
    instructions: str

class SummaryResult(TypedDict):
    summary: str | None
    topics: list[str]
    truncated: bool

class SummaryOperation(SummaryInput):
    action: Literal["summary"]

class ProfileInput(TypedDict, total=False):
    agent: str
    run: str
    asOf: str
    filters: Filters

class ProfileResult(TypedDict):
    facts: list[Fact]
    categories: dict[str, list[str]]
    summaries: list[Fact]

class ProfileOperation(ProfileInput):
    action: Literal["profile"]

class _ForgetInput(TypedDict):
    topics: list[str]

class ForgetInput(_ForgetInput, total=False):
    agent: str
    run: str
    preview: bool
    ifMatch: str

class ForgetResult1(TypedDict):
    updated: Literal[True]

class ForgetResult2(TypedDict):
    updated: Literal[False]
    versions: int
    derivedVersions: int
    jobs: int
    confirmation: str

ForgetResult = ForgetResult1 | ForgetResult2

class ForgetOperation(ForgetInput):
    action: Literal["forget"]

class _FeedbackInput(TypedDict):
    topic: str
    effectiveAt: str
    rating: Literal[-2] | Literal[-1] | Literal[0] | Literal[1]

class FeedbackInput(_FeedbackInput, total=False):
    agent: str
    run: str

FeedbackResult = ForgetResult1

class FeedbackOperation(FeedbackInput):
    action: Literal["feedback"]

class _ConsolidateInput(TypedDict):
    consent: Literal[True]
    effectiveAt: str
    topics: list[str]
    target: str

class ConsolidateInput(_ConsolidateInput, total=False):
    agent: str
    run: str
    expiresAt: str
    instructions: str

ConsolidateResult = SavedFacts

class ConsolidateOperation(ConsolidateInput):
    action: Literal["consolidate"]

class Preferences(TypedDict, total=False):
    language: Literal["ko", "en", "ja"]
    pressureUnit: Literal["bar", "kPa", "psi"]
    answerFormat: Literal["checklist", "paragraph", "table"]

class PutPreferencesInput(TypedDict):
    consent: Literal[True]
    preferences: Preferences

class SavedPreferences(TypedDict):
    preferences: Preferences
    expiresAt: str

class EmptyPreferences(TypedDict):
    preferences: None
    expiresAt: None

PreferencesResult = SavedPreferences | EmptyPreferences

class _SavingsInput(TypedDict):
    requestId: str
    beforeTokens: int
    afterTokens: int

class SavingsInput(_SavingsInput, total=False):
    inputUsdPerMillion: float

class EventsQuery(TypedDict, total=False):
    before: str
    limit: int

class ProjectEvent(TypedDict):
    id: str
    type: str
    createdAt: str

class EventsResult(TypedDict):
    events: list[ProjectEvent]
    next: str | None

MemoryOperation = (
    ReviewOperation
    |     CaptureOperation
    |     AddOperation
    |     ImportOperation
    |     ExtractOperation
    |     DocumentOperation
    |     AnswerOperation
    |     SearchOperation
    |     TraverseOperation
    |     ProvenanceOperation
    |     GetOperation
    |     KnowledgeOperation
    |     RetireOperation
    |     HistoryOperation
    |     ListOperation
    |     ConfigureOperation
    |     SettingsOperation
    |     ExportOperation
    |     StructuredExportOperation
    |     EnqueueOperation
    |     JobOperation
    |     CancelOperation
    |     SummaryOperation
    |     ProfileOperation
    |     ForgetOperation
    |     FeedbackOperation
    |     ConsolidateOperation
)
