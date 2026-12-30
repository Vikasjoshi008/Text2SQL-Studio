import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

_llm_instance = None
_langfuse_handler = None


def get_llm():
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = init_chat_model(
            "groq:openai/gpt-oss-120b",
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0,
        )
    return _llm_instance


def get_langfuse_handler():
    global _langfuse_handler
    if _langfuse_handler is None:
        try:
            from langfuse.langchain import CallbackHandler
            _langfuse_handler = CallbackHandler()
        except ImportError:
            _langfuse_handler = None
    return _langfuse_handler