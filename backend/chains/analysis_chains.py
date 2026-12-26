from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from backend.schemas import CombinedAnalysis
from backend.llm_config import get_llm


def build_combined_analysis_chain():
    parser = PydanticOutputParser(pydantic_object=CombinedAnalysis)
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """You analyze natural language database questions against a provided schema.
Do NOT write SQL. Analyze and return structured JSON with:
1. query_type: simple_select | aggregate | join | unclear
2. needs_join / needs_aggregation booleans
3. has_ambiguity + vague_terms (e.g., 'recent', 'active', 'top', 'best' if undefined in schema)
4. schema_valid / missing_elements / safe_to_generate (check if needed columns exist in DATABASE CONTEXT)

{format_instructions}""",
        ),
        ("human", "DATABASE CONTEXT:\n{database_context}\n\nQUESTION:\n{question}"),
    ]).partial(format_instructions=parser.get_format_instructions())

    return prompt | get_llm() | parser