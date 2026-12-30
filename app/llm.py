"""One interface to all three providers, returning validated structured output."""
import time
from typing import TypeVar

from google import genai
from google.genai import types
from groq import Groq
from openai import OpenAI
from pydantic import BaseModel

from app import config

DEFAULT_MODELS = {
    "gemini": "gemini-3.8-flash",
    "groq": "openai/gpt-oss-120b",
    "openai": "gpt-6-luna",
}

ATTEMPTS = 3
Answer = TypeVar("Answer", bound=BaseModel)


def model_for(provider: str) -> str:
    """The model can be changed in .env, e.g. GEMINI_MODEL=..."""
    return config.get(f"{provider.upper()}_MODEL", DEFAULT_MODELS[provider])


def _request(provider: str, system: str, prompt: str, schema: type[BaseModel] | None) -> str:
    if provider not in DEFAULT_MODELS:
        raise ValueError(f"Unknown provider: {provider}")
    api_key = config.require(f"{provider.upper()}_API_KEY")
    model = model_for(provider)

    if provider == "gemini":
        options = {"system_instruction": system}
        if schema:
            options["response_mime_type"] = "application/json"
            options["response_json_schema"] = schema.model_json_schema()
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model, contents=prompt, config=types.GenerateContentConfig(**options)
        )
        return response.text or ""

    options = {}
    if schema:
        options["response_format"] = {
            "type": "json_schema",
            "json_schema": {
                "name": schema.__name__,
                "strict": True,
                "schema": schema.model_json_schema(),
            },
        }
    client_class = Groq if provider == "groq" else OpenAI
    client = client_class(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        **options,
    )
    return response.choices[0].message.content or ""


def generate(provider: str, system: str, prompt: str) -> str:
    """Plain text reply."""
    return _request(provider, system, prompt, None)


def generate_structured(provider: str, system: str, prompt: str, schema: type[Answer]) -> Answer:
    """Reply parsed into the given Pydantic model. Retries busy servers and bad JSON."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            return schema.model_validate_json(_request(provider, system, prompt, schema))
        except (ValueError, RuntimeError):
            # ValueError covers invalid JSON; RuntimeError is a missing key.
            if attempt == ATTEMPTS or not config.get(f"{provider.upper()}_API_KEY"):
                raise
        except Exception as error:
            status = getattr(error, "status_code", None) or getattr(error, "code", None)
            if attempt == ATTEMPTS or status not in (429, 500, 502, 503):
                raise
        time.sleep(2 * attempt)
