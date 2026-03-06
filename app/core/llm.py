"""
LLM factory – returns a ChatGroq instance configured via .env.
Centralises model selection so every agent node uses the same setup.
"""

import os
import time
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

load_dotenv()

# Default model – fast & cheap.  Switch to "mixtral-8x7b-32768" for
# tasks that benefit from a larger 32 K context window.
DEFAULT_MODEL = "groq/compound"


def get_llm(model_name: str = DEFAULT_MODEL, temperature: float = 0.0) -> ChatGroq:
    """Return a ChatGroq LLM instance."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GROQ_API_KEY is not set.  Add it to your .env file."
        )
    return ChatGroq(
        model=model_name,
        temperature=temperature,
        api_key=api_key,
    )


def invoke_llm_safe(
    llm: ChatGroq,
    system_prompt: str,
    user_prompt: str,
    retries: int = 5,
    wait_seconds: int = 15,
) -> str:
    """
    Call the LLM with automatic retry + back-off for rate-limit errors.
    Returns the raw text content of the AI response.
    """
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ]
    for attempt in range(1, retries + 1):
        try:
            response = llm.invoke(messages)
            return response.content
        except Exception as exc:
            error_str = str(exc).lower()
            if "rate" in error_str or "429" in error_str:
                print(
                    f"  ⏳ Rate-limited (attempt {attempt}/{retries}). "
                    f"Waiting {wait_seconds}s …"
                )
                time.sleep(wait_seconds)
                wait_seconds *= 2          # exponential back-off
            else:
                raise
    raise RuntimeError("LLM call failed after all retries (rate-limited).")
