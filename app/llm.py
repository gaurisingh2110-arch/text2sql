"""One function to talk to any of the three providers."""
from google import genai
from google.genai import types
from groq import Groq
from openai import OpenAI

from app import config

DEFAULT_MODELS = {
    "gemini": "gemini-3.8-flash",
    "groq": "openai/gpt-oss-120b",
    "openai": "gpt-6-luna",
}


def model_for(provider: str) -> str:
    """The model can be changed in .env, e.g. GEMINI_MODEL=..."""
    return config.get(f"{provider.upper()}_MODEL", DEFAULT_MODELS[provider])


def generate(provider: str, system: str, prompt: str) -> str:
    """Send a system instruction and a user prompt, get text back."""
    if provider not in DEFAULT_MODELS:
        raise ValueError(f"Unknown provider: {provider}")
    api_key = config.require(f"{provider.upper()}_API_KEY")
    model = model_for(provider)

    if provider == "gemini":
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(system_instruction=system),
        )
        return response.text or ""

    client_class = Groq if provider == "groq" else OpenAI
    client = client_class(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content or ""
