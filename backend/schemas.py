from pydantic import BaseModel, Field
from typing import List, Literal


# --- Final output schema (matches your original PDF) ---
class TextToSQLOutput(BaseModel):
    sql_query: str
    explanation: str
    tables_used: List[str]
    conditions_applied: List[str]


# --- Individual analysis chain outputs (kept for reference/compatibility) ---
class IntentAnalysis(BaseModel):
    query_type: Literal["simple_select", "aggregate", "join", "unclear"] = Field(
        description="Type of SQL query required"
    )
    needs_join: bool = Field(description="Whether multiple tables are involved")
    needs_aggregation: bool = Field(
        description="Whether COUNT/SUM/AVG etc. is needed"
    )


class AmbiguityAnalysis(BaseModel):
    has_ambiguity: bool = Field(description="Whether vague terms exist")
    vague_terms: List[str] = Field(
        default_factory=list,
        description="Detected vague terms like 'recent', 'active', 'top'",
    )
    clarification_needed: str = Field(
        default="", description="What clarification is needed if any"
    )


class SchemaComplianceAnalysis(BaseModel):
    schema_valid: bool = Field(
        description="Whether all referenced columns exist in schema"
    )
    missing_elements: List[str] = Field(
        default_factory=list,
        description="Missing columns/tables not in provided schema",
    )
    safe_to_generate: bool = Field(
        description="Whether SQL can safely be generated without hallucinating"
    )


# --- Combined Analysis Schema (1 single LLM call instead of 3) ---
class CombinedAnalysis(BaseModel):
    query_type: Literal["simple_select", "aggregate", "join", "unclear"] = Field(
        description="Type of SQL query required"
    )
    needs_join: bool = Field(description="Whether multiple tables are involved")
    needs_aggregation: bool = Field(
        description="Whether COUNT/SUM/AVG etc. is needed"
    )
    has_ambiguity: bool = Field(description="Whether vague terms exist")
    vague_terms: List[str] = Field(
        default_factory=list,
        description="Detected vague terms like 'recent', 'active', 'top'",
    )
    clarification_needed: str = Field(
        default="", description="What clarification is needed if any"
    )
    schema_valid: bool = Field(
        description="Whether all referenced columns exist in schema"
    )
    missing_elements: List[str] = Field(
        default_factory=list,
        description="Missing columns/tables not in provided schema",
    )
    safe_to_generate: bool = Field(
        description="Whether SQL can safely be generated without hallucinating"
    )


# --- Ticket output ---
class TicketOutput(BaseModel):
    priority: Literal["READY_TO_EXECUTE", "NEEDS_CLARIFICATION", "HUMAN_REVIEW"]
    assigned_handler: str
    human_review_required: bool
    ambiguity_flags: List[str]
    tables_used: List[str]
    generated_sql: str
    explanation: str