import os
import json
from dotenv import load_dotenv # type: ignore[import-not-found]
import httpx

load_dotenv() 
MODAL_WORKFLOW_URL = os.getenv("MODAL_WORKFLOW_URL", "").strip()
from backend.guardrails import validate_input, validate_output
from backend.sandbox import execute_sql_sandbox
from fastapi import FastAPI, Request, Depends, HTTPException  # type: ignore[import-not-found]
from fastapi.middleware.cors import CORSMiddleware  # type: ignore[import-not-found]
from fastapi.responses import JSONResponse  # type: ignore[import-not-found]
from fastapi.exceptions import RequestValidationError  # type: ignore[import-not-found]
from starlette.exceptions import HTTPException as StarletteHTTPException  # type: ignore[import-not-found]
from sqlalchemy.orm import Session


from backend.database import Base, engine, get_db
from backend.models import QueryHistory, User
from backend.auth import get_current_user
from backend.auth_routes import router as auth_router
from backend.workflow import build_workflow
from backend.llm_config import get_langfuse_handler
from langfuse import get_client  # type: ignore[import-not-found]
from backend.cache import get_cached_result, set_cached_result

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Text2SQL Studio")
app.include_router(auth_router)


raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173")
if isinstance(raw_origins, str):
    origins = [o.strip() for o in raw_origins.split(",") if o.strip()]
else:
    origins = ["http://localhost:5173"]

# Fallback if empty
if not origins:
    origins = ["http://localhost:5173"]

@app.middleware("http")
async def add_coop_header(request, call_next):
    response = await call_next(request)
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin-allow-popups"
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins= origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

workflow = build_workflow()

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return JSONResponse(
            status_code=404,
            content={
                "error": "Not Found",
                "message": f"The requested endpoint '{request.url.path}' does not exist.",
                "status_code": 404,
            },
        )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "HTTP Error",
            "message": str(exc.detail),
            "status_code": exc.status_code,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation Error",
            "message": "Invalid request payload. Please check your input fields.",
            "details": exc.errors(),
            "status_code": 422,
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    origin = request.headers.get("Origin")
    headers = {}
    if origin:
        headers["Access-Control-Allow-Origin"] = origin
        headers["Access-Control-Allow-Credentials"] = "true"
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "Something went wrong while processing your request. Please try again.",
            "status_code": 500,
        },
        headers=headers,  # <-- THIS IS THE MISSING PIECE
    )

@app.get("/")
def root():
    return {
        "app": "Text2SQL Studio API",
        "docs": "/docs",
        "health": "/health",
    }

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/generate")
def generate(
    payload: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    database_context = payload.get("database_context", "")
    question = payload.get("question", "")

    # 1. Input Guardrails
    input_ok, input_errors = validate_input(database_context, question)
    if not input_ok:
        return JSONResponse(
            status_code=400,
            content={
                "error": "Input blocked by guardrails",
                "message": "; ".join(input_errors),
                "reasons": input_errors,
            },
        )

    # 2. Redis cache check
    cached = get_cached_result(database_context, question)

    if cached:
        output_dict = cached["output"]
        ticket_dict = cached["ticket"]
        output_ok, output_errors = validate_output(
            database_context=database_context,
            question=question,
            sql_query=output_dict["sql_query"],
            tables_used=output_dict["tables_used"],
            conditions_applied=output_dict["conditions_applied"],
        )
    else:
        langfuse_handler = get_langfuse_handler()

        output_dict = None
        ticket_dict = None

        if MODAL_WORKFLOW_URL:
            try:
                response = httpx.post(
                    MODAL_WORKFLOW_URL,
                    json={
                        "database_context": database_context,
                        "question": question,
                    },
                    timeout=120.0,
                )
                response.raise_for_status()
                modal_result = response.json()
                output_dict = modal_result["output"]
                ticket_dict = modal_result["ticket"]
                print("[MODAL] Workflow executed via Modal")
            except Exception as e:
                print(f"[MODAL] Failed, falling back to local workflow: {e}")
                output_dict = None
                ticket_dict = None

        if output_dict is None:
            result = workflow.invoke(
                {
                    "database_context": database_context,
                    "question": question,
                },
                config={"callbacks": [langfuse_handler]} if langfuse_handler else {},
            )
            get_client().flush()
            output = result["output"]
            ticket = result["ticket"]
            output_dict = output.model_dump()
            ticket_dict = ticket.model_dump()
            print("[MODAL] Workflow executed locally (fallback)")

        output_ok, output_errors = validate_output(
            database_context=database_context,
            question=question,
            sql_query=output_dict["sql_query"],
            tables_used=output_dict["tables_used"],
            conditions_applied=output_dict["conditions_applied"],
        )

        if output_ok:
            set_cached_result(
                database_context,
                question,
                {"output": output_dict, "ticket": ticket_dict},
            )

    history = QueryHistory(
        user_id=current_user.id,
        database_context=database_context,
        question=question,
        sql_query=output_dict["sql_query"],
        explanation=output_dict["explanation"],
        tables_used=json.dumps(output_dict["tables_used"]),
        conditions_applied=json.dumps(output_dict["conditions_applied"]),
        ticket_json=json.dumps(ticket_dict),
    )
    db.add(history)
    db.commit()
    db.refresh(history)

    return {
        "id": history.id,
        "sql_query": output_dict["sql_query"],
        "explanation": output_dict["explanation"],
        "tables_used": output_dict["tables_used"],
        "conditions_applied": output_dict["conditions_applied"],
        "ticket": ticket_dict,
        "guardrail_warnings": output_errors,
        "created_at": history.created_at.isoformat() or None,
    }

@app.post("/execute")
def execute_sql(
    payload: dict,
    current_user: User = Depends(get_current_user),
):
    database_context = payload.get("database_context", "")
    sql_query = payload.get("sql_query", "")

    if not database_context or not sql_query:
        raise HTTPException(
            status_code=400,
            detail="Both database_context and sql_query are required",
        )

    return execute_sql_sandbox(database_context, sql_query)

@app.get("/history")
def get_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(QueryHistory)
        .filter(QueryHistory.user_id == current_user.id)
        .order_by(QueryHistory.id.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": r.id,
            "database_context": r.database_context,
            "question": r.question,
            "sql_query": r.sql_query,
            "explanation": r.explanation,
            "tables_used": json.loads(r.tables_used), # type: ignore
            "conditions_applied": json.loads(r.conditions_applied), # type: ignore
            "ticket": json.loads(r.ticket_json), # type: ignore
            "created_at": r.created_at.isoformat() if r.created_at else None, # type: ignore
        }
        for r in rows
    ]