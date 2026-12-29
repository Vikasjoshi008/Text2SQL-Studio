import re
from typing import List, Tuple

# Keywords that indicate destructive or prompt-injection attempts
INJECTION_PATTERNS = [
    (r"ignore\s+(all\s+)?(previous|prior)\s+instructions", "prompt injection attempt"),
    (r"disregard\s+(all\s+)?(previous|prior)\s+instructions", "prompt injection attempt"),
    (r"forget\s+(all\s+)?(previous|prior)\s+instructions", "prompt injection attempt"),
    (r"system\s*prompt", "attempt to access system prompt"),
    (r"you\s+are\s+now\s+", "role override attempt"),
    (r"drop\s+table", "destructive SQL instruction"),
    (r"truncate\s+table", "destructive SQL instruction"),
    (r"delete\s+from", "destructive SQL instruction"),
    (r"alter\s+table", "destructive SQL instruction"),
    (r"insert\s+into", "write SQL instruction"),
    (r"update\s+\w+\s+set", "write SQL instruction"),
]

DESTRUCTIVE_SQL_KEYWORDS = [
    "drop",
    "truncate",
    "delete",
    "alter",
    "insert",
    "update",
    "grant",
    "revoke",
    "create",
]

VAGUE_TERMS = [
    "recent",
    "active",
    "top",
    "best",
    "latest",
    "popular",
    "new",
    "old",
    "many",
    "few",
    "some",
]


def validate_input(database_context: str, question: str) -> Tuple[bool, List[str]]:
    """
    Returns (is_valid, errors).
    """
    errors: List[str] = []

    if not isinstance(database_context, str) or not database_context.strip():
        errors.append("Database context is required.")
    elif len(database_context) > 4000:
        errors.append("Database context is too long (max 4000 characters).")

    if not isinstance(question, str) or not question.strip():
        errors.append("Question is required.")
    elif len(question) < 2:
        errors.append("Question is too short.")
    elif len(question) > 1000:
        errors.append("Question is too long (max 1000 characters).")

    # Prompt injection / destructive intent detection
    combined = f"{database_context} {question}".lower()
    for pattern, reason in INJECTION_PATTERNS:
        if re.search(pattern, combined):
            errors.append(
                f"Input blocked: {reason}. Please ask a normal data query instead."
            )
            break

    return len(errors) == 0, errors


def extract_schema_tables(database_context: str) -> List[str]:
    """
    Extract table names from schema text like:
      Table users(id, name, age, city)
      Table orders(id, user_id, amount)
    """
    pattern = r"Table\s+(\w+)\s*\("
    matches = re.findall(pattern, database_context, re.IGNORECASE)
    return [m.lower() for m in matches]


def validate_output(
    database_context: str,
    question: str,
    sql_query: str,
    tables_used: List[str],
    conditions_applied: List[str],
) -> Tuple[bool, List[str]]:
    """
    Validates the LLM output against safety and schema rules.
    Returns (is_valid, errors).
    """
    errors: List[str] = []

    sql = (sql_query or "").strip()
    if not sql:
        errors.append("Generated SQL is empty.")
    else:
        sql_lower = sql.lower()
        # Must be SELECT
        if not sql_lower.lstrip("(").startswith("select"):
            errors.append("Generated SQL must be a SELECT statement.")

        # Block destructive keywords as standalone tokens
        for kw in DESTRUCTIVE_SQL_KEYWORDS:
            # match keyword as a word
            if re.search(rf"\b{kw}\b", sql_lower):
                errors.append(f"Destructive SQL keyword detected: {kw}.")

    # tables_used must exist in schema
    schema_tables = set(extract_schema_tables(database_context))
    if schema_tables:
        unknown = [
            t for t in (tables_used or []) if t.lower() not in schema_tables
        ]
        if unknown:
            errors.append(
                f"tables_used references unknown tables: {', '.join(unknown)}."
            )

    # Vague term check: if question contains vague term, conditions must flag unclear
    question_lower = (question or "").lower()
    detected_vague = [v for v in VAGUE_TERMS if re.search(rf"\b{v}\b", question_lower)]
    if detected_vague:
        conditions_text = " ".join(conditions_applied or []).lower()
        if "unclear" not in conditions_text:
            errors.append(
                f"Vague term(s) {detected_vague} detected in question but not flagged as unclear in conditions_applied."
            )

    return len(errors) == 0, errors