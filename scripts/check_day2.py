"""Check that the schema reader and each LLM provider work."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import config, llm  # noqa: E402
from app.schema import get_schema_text  # noqa: E402


def main() -> None:
    print("=== SCHEMA ===")
    print(get_schema_text())

    print("\n=== PROVIDERS ===")
    for provider in llm.DEFAULT_MODELS:
        if not config.get(f"{provider.upper()}_API_KEY"):
            print(f"{provider:7} SKIPPED (no key in .env)")
            continue
        try:
            reply = llm.generate(provider, "You are a helpful assistant.", "Reply with the word: ready")
            print(f"{provider:7} OK ({llm.model_for(provider)}): {reply.strip()}")
        except Exception as error:
            print(f"{provider:7} FAILED: {type(error).__name__}: {str(error)[:200]}")


if __name__ == "__main__":
    main()
