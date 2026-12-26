from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from backend.schemas import TextToSQLOutput
from backend.llm_config import get_llm


def _build_sql_chain(instructions: str):
    parser = PydanticOutputParser(pydantic_object=TextToSQLOutput)
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            f"""{instructions}
Rules:
- ONLY use tables and columns explicitly listed in DATABASE CONTEXT. Never assume missing schema.
- Mark vague conditions as "unclear: <term> undefined" in conditions_applied.
- Return ONLY valid structured output.

{{format_instructions}}""",
        ),
        ("human", "DATABASE CONTEXT:\n{database_context}\n\nQUESTION:\n{question}"),
    ]).partial(format_instructions=parser.get_format_instructions())

    return prompt | get_llm() | parser


def build_simple_select_chain():
    return _build_sql_chain(
        "Generate a simple single-table SELECT SQL query."
    )


def build_aggregate_chain():
    return _build_sql_chain(
        "Generate a SQL query using aggregation (COUNT, SUM, AVG, etc.)."
    )


def build_join_chain():
    return _build_sql_chain(
        "Generate a SQL query joining multiple tables."
    )


def build_clarification_chain():
    return _build_sql_chain(
        "The question is ambiguous or references missing schema elements. "
        "Generate a safe fallback query without hallucinating columns. "
        "Flag unclear terms in conditions_applied as 'unclear: <reason>'."
    )