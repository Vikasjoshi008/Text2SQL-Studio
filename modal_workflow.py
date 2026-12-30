import modal

app = modal.App("text2sql-workflow")

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "fastapi[standard]",
        "langchain",
        "langchain-core",
        "langchain-groq",
        "pydantic",
        "python-dotenv",
    )
    .add_local_dir("backend/chains", remote_path="/root/backend/chains")
    .add_local_file("backend/llm_config.py", remote_path="/root/backend/llm_config.py")
    .add_local_file("backend/schemas.py", remote_path="/root/backend/schemas.py")
    .add_local_file("backend/workflow.py", remote_path="/root/backend/workflow.py")
    .add_local_file("backend/__init__.py", remote_path="/root/backend/__init__.py")
    .add_local_file("backend/chains/__init__.py", remote_path="/root/backend/chains/__init__.py")
)

groq_secret = modal.Secret.from_name("text2sql-groq-secret")


@app.function(
    image=image,
    secrets=[groq_secret],
    timeout=120,
)
@modal.fastapi_endpoint(method="POST", docs=True)
def generate_sql(payload: dict):
    import sys
    sys.path.insert(0, "/root")

    from backend.workflow import build_workflow

    workflow = build_workflow()
    result = workflow.invoke({
        "database_context": payload.get("database_context", ""),
        "question": payload.get("question", ""),
    })

    output = result["output"]
    ticket = result["ticket"]

    return {
        "output": output.model_dump(),
        "ticket": ticket.model_dump(),
    }