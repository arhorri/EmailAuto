"""Interactive .env setup: enter your API key, pick a model from the live list."""

from __future__ import annotations

import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _read_env(env_path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.startswith("#"):
                k, _, v = line.partition("=")
                result[k.strip()] = v.strip()
    return result


def _write_env(env_path: Path, values: dict[str, str]) -> None:
    lines = [f"{k}={v}" for k, v in values.items()]
    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _is_chat_model(model_id: str) -> bool:
    if ":" in model_id:          # fine-tuned, skip
        return False
    prefixes = ("gpt-4", "gpt-3.5-turbo", "o1", "o3", "o4")
    if not any(model_id.startswith(p) for p in prefixes):
        return False
    skip = ("audio", "realtime", "instruct", "tts", "whisper", "embedding")
    return not any(s in model_id for s in skip)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    env_path = Path(".env")
    example_path = Path(".env.example")

    existing = _read_env(env_path)
    existing_key = existing.get("OPENAI_API_KEY", "")
    placeholder = "sk-your-key-here"

    # ── Step 1: API key ──────────────────────────────────────────────────────
    print("=" * 55)
    print("  profmail — environment setup")
    print("=" * 55)

    if existing_key and existing_key != placeholder:
        masked = existing_key[:8] + "..." + existing_key[-4:]
        ans = input(f"\nExisting key found ({masked}). Keep it? [Y/n]: ").strip().lower()
        api_key = existing_key if ans in ("", "y", "yes") else input("New API key: ").strip()
    else:
        print("\nGet your key at https://platform.openai.com/api-keys")
        api_key = input("Enter your OpenAI API key: ").strip()

    if not api_key or api_key == placeholder:
        print("No valid key provided. Exiting.")
        sys.exit(1)

    # ── Step 2: fetch models ─────────────────────────────────────────────────
    try:
        import openai
    except ImportError:
        print("\nopenai package not found. Run:  pip install openai")
        sys.exit(1)

    print("\nFetching available models from OpenAI...")
    try:
        client = openai.OpenAI(api_key=api_key)
        all_models = client.models.list().data
    except openai.AuthenticationError:
        print("Authentication failed — check your API key and try again.")
        sys.exit(1)
    except openai.APIConnectionError as exc:
        print(f"Connection error: {exc}")
        sys.exit(1)

    chat_models = sorted(
        [m.id for m in all_models if _is_chat_model(m.id)],
        key=lambda x: (
            # push flagship models to the top
            0 if x.startswith("gpt-4o") and "-mini" not in x and "-audio" not in x else
            1 if x.startswith("gpt-4o-mini") else
            2 if x.startswith("o") else
            3 if x.startswith("gpt-4") else
            4,
            x,
        ),
    )

    if not chat_models:
        print("No chat models found — defaulting to gpt-4o.")
        chosen = "gpt-4o"
    else:
        default = "gpt-4o" if "gpt-4o" in chat_models else chat_models[0]
        print()
        for i, model in enumerate(chat_models, 1):
            tag = "  ← default" if model == default else ""
            print(f"  {i:2d}.  {model}{tag}")

        print()
        while True:
            raw = input(f"Choose [1-{len(chat_models)}]  (Enter = {default}): ").strip()
            if raw == "":
                chosen = default
                break
            if raw.isdigit() and 1 <= int(raw) <= len(chat_models):
                chosen = chat_models[int(raw) - 1]
                break
            print(f"  Please enter a number between 1 and {len(chat_models)}.")

    # ── Step 3: write .env ───────────────────────────────────────────────────
    # Preserve any extra vars (e.g. INPUTS_DIR, OUTPUTS_DIR) from an existing file
    base: dict[str, str] = {}
    if example_path.exists():
        base = _read_env(example_path)
    base.update(existing)
    base["OPENAI_API_KEY"] = api_key
    base["OPENAI_MODEL"] = chosen

    _write_env(env_path, base)

    print()
    print("✓  .env written:")
    print(f"   OPENAI_API_KEY = {api_key[:8]}...{api_key[-4:]}")
    print(f"   OPENAI_MODEL   = {chosen}")
    print()
    print("You're ready to run:  python profmail.py")


if __name__ == "__main__":
    main()
