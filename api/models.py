from pydantic import BaseModel, Field

from config import settings

class ChatRequest(BaseModel):
    message: str = Field(..., max_length=settings.max_message_length, description="The message from the user")
    session_id: str | None = Field(default=None, description="The session ID if continuing a conversation")

class Verification(BaseModel):
    """What the grounding checks found, in a form the UI can show directly."""
    status: str = Field(description="verified | rewritten | flagged | unverified")
    reason: str | None = Field(default=None, description="For unverified answers: simple_question or no_evidence")
    claims_checked: int = 0
    claims_supported: int = 0
    claims_flagged: int = Field(default=0, description="Claims not supported by the evidence in the final draft")
    conflicts: int = 0
    citations_found: int = 0
    invalid_citations: int = 0
    revision_requested: bool = Field(default=False, description="The model was asked to revise its draft once")
    sections_rewritten: int = Field(default=0, description="Sections rewritten by the grounding gate")
    score_first_draft: float | None = Field(default=None, description="Grounding score of the first draft (0-1)")
    score_before_rewrite: float | None = Field(default=None, description="Grounding score of the final draft before rewriting")
    score_after_rewrite: float | None = Field(default=None, description="Grounding score after rewriting (null if nothing was rewritten)")


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    iterations: int
    tool_calls: int
    duration_ms: int | None = Field(default=None, description="Server-side time to produce the answer")
    verification: Verification | None = None
    sources: list[dict] | None = None
    trace: list[dict] | None = None

class HealthResponse(BaseModel):
    status: str

class DeleteSessionResponse(BaseModel):
    status: str

class ReadyResponse(BaseModel):
    status: str
    llm_provider: str
    vector_db: str

class ConfigResponse(BaseModel):
    environment: str
    llm_provider: str
    vector_db: str
    max_agent_iterations: int
    max_reflection_attempts: int
    max_message_length: int
