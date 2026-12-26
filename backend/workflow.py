from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableBranch
from backend.chains.analysis_chains import build_combined_analysis_chain
from backend.chains.reply_chains import (
    build_simple_select_chain,
    build_aggregate_chain,
    build_join_chain,
    build_clarification_chain,
)
from backend.schemas import TicketOutput


def build_workflow():
    analysis_chain = build_combined_analysis_chain()
    simple_chain = build_simple_select_chain()
    aggregate_chain = build_aggregate_chain()
    join_chain = build_join_chain()
    clarification_chain = build_clarification_chain()

    # STEP 6: Parallel execution (analysis + preserve original input)
    parallel_analysis = RunnableParallel(
        analysis=analysis_chain,
        original=RunnablePassthrough(),
    )

    # STEP 8: Routing helper
    def choose_branch(data):
        a = data["analysis"]
        if a.has_ambiguity or not a.schema_valid or not a.safe_to_generate or a.query_type == "unclear":
            return "clarification"
        if a.query_type == "join" or a.needs_join:
            return "join"
        if a.query_type == "aggregate" or a.needs_aggregation:
            return "aggregate"
        return "simple_select"

    def run_clarification(d):
        return clarification_chain.invoke(d["original"])

    def run_join(d):
        return join_chain.invoke(d["original"])

    def run_aggregate(d):
        return aggregate_chain.invoke(d["original"])

    def run_simple(d):
        return simple_chain.invoke(d["original"])

    branch = RunnableBranch(
        (lambda d: choose_branch(d) == "clarification", run_clarification),
        (lambda d: choose_branch(d) == "join", run_join),
        (lambda d: choose_branch(d) == "aggregate", run_aggregate),
        run_simple,
    )

    # STEP 9 & 10: Attach SQL result and build business ticket
    def create_ticket(data):
        a = data["analysis"]
        sql_out = data["sql_output"]

        needs_review = (
            a.has_ambiguity or not a.schema_valid or not a.safe_to_generate
        )

        if needs_review:
            priority = "NEEDS_CLARIFICATION"
            handler = "Human Review Team"
        else:
            priority = "READY_TO_EXECUTE"
            handler = "SQL Executor"

        ticket = TicketOutput(
            priority=priority,
            assigned_handler=handler,
            human_review_required=needs_review,
            ambiguity_flags=a.vague_terms,
            tables_used=sql_out.tables_used,
            generated_sql=sql_out.sql_query,
            explanation=sql_out.explanation,
        )

        return {"output": sql_out, "ticket": ticket}

    workflow = (
        parallel_analysis
        | RunnablePassthrough.assign(sql_output=branch)
        | create_ticket
    )

    return workflow