#!/usr/bin/env python3
"""
Garland Open AI — Open-Source AI Assistant Starter
==================================================
A simple personal AI assistant template that uses OPEN models.

Modes:
  1. Demo / offline (default) — canned replies, no key, no network.
     Run:  python3 open_ai.py
  2. Ollama (local open model) — talks to a model running on your
     own computer via Ollama at http://localhost:11434
     Run:  python3 open_ai.py --ollama
           python3 open_ai.py --ollama --model llama3.2
  3. OpenAI-compatible endpoint — any server that speaks the
     OpenAI chat-completions format (a local server, a hosted
     open-model provider, etc.). You supply the endpoint and key.
     Run:  python3 open_ai.py --endpoint https://example.com/v1 \
               --api-key YOUR_KEY --model your-model-name

What this is NOT:
  - It is NOT OpenAI, ChatGPT, or any frontier model.
  - It does NOT claim to beat OpenAI / ChatGPT on capability.
    Local open models are smaller and their answers vary a lot
    with the model you choose. See OPEN_MODELS.md.
  - It does NOT send files, ask for passwords, make purchases,
    move money, or access email / calendar / accounts.
  - Demo mode is canned replies only. Live mode needs YOUR
    Ollama install or YOUR endpoint and YOUR key, and any costs
    are yours, with that provider.

No API keys are stored in this file. Never put a real key in
source code — use an environment variable or a command-line flag.
"""

import argparse
import json
import os
import sys

try:
    import requests
except ImportError:  # Clear fallback if requests is not installed.
    requests = None

DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_MODEL = "llama3.2"

# Demo replies — canned, offline, no network at all.
DEMO_REPLIES = {
    "hello": (
        "Hello! I'm Garland Open AI, running in demo mode — no model "
        "is connected, so I'm using built-in replies. Try asking me "
        "to help plan your day, draft a short message, or make a list."
    ),
    "plan": (
        "In demo mode I can: chat, help you plan, draft short messages, "
        "make simple lists, and explain things. Connect Ollama or an "
        "OpenAI-compatible endpoint to switch on live answers from a "
        "model you choose. Type /quit to stop, /clear to clear history."
    ),
    "default": (
        "That's a good question. In demo mode I only have canned replies, "
        "so I can't give a real answer to that one. Connect Ollama "
        "(python3 open_ai.py --ollama) or an OpenAI-compatible endpoint "
        "to get live answers from a model you choose."
    ),
}


def load_config(path):
    """Load an optional JSON config file. Returns {} if absent."""
    if not path or not os.path.exists(path):
        return {}
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            print("Warning: config file must contain a JSON object; ignoring it.")
            return {}
        return data
    except json.JSONDecodeError as e:
        print(f"Error: config file {path} is not valid JSON: {e}")
        sys.exit(1)
    except OSError as e:
        print(f"Error: could not read config file {path}: {e}")
        sys.exit(1)


def demo_reply(user_text, history):
    """Pick a canned reply for demo/offline mode."""
    text = user_text.lower()
    if any(w in text for w in ("hello", "hi", "hey", "g'day", "gday")):
        return DEMO_REPLIES["hello"]
    if any(w in text for w in ("plan", "today", "schedule", "list", "draft", "message", "help")):
        return DEMO_REPLIES["plan"]
    if "thank" in text:
        return "You're welcome — happy to help."
    return DEMO_REPLIES["default"]


def ollama_reply(user_text, history, base_url, model, temperature=0.7):
    """Ask a local Ollama model. Returns (reply, error)."""
    if requests is None:
        return None, (
            "The 'requests' library is not installed, so I can't reach "
            "Ollama. Install it with: pip install requests — then try again."
        )
    messages = history + [{"role": "user", "content": user_text}]
    try:
        resp = requests.post(
            base_url.rstrip("/") + "/api/chat",
            json={"model": model, "messages": messages, "stream": False,
                  "options": {"temperature": temperature}},
            timeout=120,
        )
    except requests.exceptions.ConnectionError:
        return None, (
            f"Could not reach Ollama at {base_url}. Is Ollama running? "
            "Start it, then pull a model, e.g. 'ollama pull llama3.2'. "
            "See OPEN_MODELS.md for the steps."
        )
    except requests.exceptions.Timeout:
        return None, "Ollama took too long to reply (120s). Try a smaller model."
    except requests.RequestException as e:
        return None, f"Error talking to Ollama: {e}"
    if resp.status_code == 404:
        return None, (
            f"Ollama replied 'model not found' for '{model}'. "
            f"Pull it first, e.g. 'ollama pull {model}'."
        )
    if resp.status_code != 200:
        return None, f"Ollama returned HTTP {resp.status_code}: {resp.text[:200]}"
    try:
        data = resp.json()
        return data["message"]["content"].strip(), None
    except (ValueError, KeyError):
        return None, "Ollama replied in a format I didn't understand."


def openai_compatible_reply(user_text, history, endpoint, api_key, model, temperature=0.7):
    """Ask any OpenAI-compatible chat-completions endpoint."""
    if requests is None:
        return None, (
            "The 'requests' library is not installed, so I can't reach "
            "that endpoint. Install it with: pip install requests."
        )
    if not api_key:
        return None, (
            "No API key supplied. Set OPENAI_API_KEY or pass --api-key. "
            "Never put a real key in source code."
        )
    messages = history + [{"role": "user", "content": user_text}]
    try:
        resp = requests.post(
            endpoint.rstrip("/") + "/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={"model": model, "messages": messages, "temperature": temperature},
            timeout=120,
        )
    except requests.exceptions.ConnectionError:
        return None, f"Could not reach the endpoint at {endpoint}. Check the URL."
    except requests.exceptions.Timeout:
        return None, "The endpoint took too long to reply (120s)."
    except requests.RequestException as e:
        return None, f"Error talking to the endpoint: {e}"
    if resp.status_code == 401:
        return None, "The endpoint rejected the API key (HTTP 401). Check your key."
    if resp.status_code != 200:
        return None, f"Endpoint returned HTTP {resp.status_code}: {resp.text[:200]}"
    try:
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip(), None
    except (ValueError, KeyError, IndexError):
        return None, "The endpoint replied in a format I didn't understand."


def main():
    parser = argparse.ArgumentParser(
        description="Garland Open AI — open-model assistant starter (demo by default)."
    )
    parser.add_argument("--config", default="config.json",
                        help="Optional JSON config file (default: config.json if present)")
    parser.add_argument("--ollama", action="store_true",
                        help="Live mode: talk to a local Ollama model")
    parser.add_argument("--ollama-url", default=None,
                        help="Ollama base URL (default: http://localhost:11434)")
    parser.add_argument("--endpoint", default=None,
                        help="OpenAI-compatible base URL, e.g. https://example.com/v1")
    parser.add_argument("--api-key", default=None,
                        help="API key for --endpoint (or set OPENAI_API_KEY)")
    parser.add_argument("--model", default=None, help="Model name to use")
    parser.add_argument("--demo", action="store_true",
                        help="Run one demo exchange (hello / plan today) and exit, no chat loop.")
    parser.add_argument("--message", default=None, metavar="TEXT",
                        help="Ask one question and exit (no interactive chat loop).")
    args = parser.parse_args()

    config = load_config(args.config)
    model = args.model or config.get("model") or DEFAULT_MODEL
    ollama_url = args.ollama_url or config.get("ollama_url") or DEFAULT_OLLAMA_URL
    endpoint = args.endpoint or config.get("endpoint") or ""
    api_key = args.api_key or os.environ.get("OPENAI_API_KEY") or config.get("api_key") or ""
    # Config values that were previously ignored: honour them, safely.
    try:
        history_limit = max(2, int(config.get("history_limit", 20)))
    except (TypeError, ValueError):
        print("Warning: bad history_limit in config; using 20.", file=sys.stderr)
        history_limit = 20
    try:
        temperature = float(config.get("temperature", 0.7))
    except (TypeError, ValueError):
        print("Warning: bad temperature in config; using 0.7.", file=sys.stderr)
        temperature = 0.7

    if args.ollama:
        mode = "ollama"
        print(f"Garland Open AI — LIVE mode, Ollama at {ollama_url}, model '{model}'")
    elif endpoint:
        mode = "endpoint"
        print(f"Garland Open AI — LIVE mode, endpoint {endpoint}, model '{model}'")
    else:
        mode = "demo"
        print("Garland Open AI — DEMO / offline mode (no model connected)")
        print("Tip: run with --ollama for a local open model, or --endpoint for")
        print("an OpenAI-compatible endpoint. See README.md and OPEN_MODELS.md.")
    print("Type /help for commands, /quit to stop.\n")

    # Non-interactive modes: --demo and --message. Useful for testing
    # and for buyers who want to try one question without a chat loop.
    if args.demo or args.message:
        demo_texts = ["hello", "help me plan today"] if args.demo else [args.message]
        for text in demo_texts:
            if not text or not text.strip():
                print('Error: --message needs some text. Example: python3 open_ai.py --message "hello"')
                return 1
            print(f"You: {text}")
            if mode == "demo":
                reply = demo_reply(text, history)
                print(f"\nGarland Open AI: {reply}\n")
            elif mode == "ollama":
                reply, error = ollama_reply(text, history, ollama_url, model, temperature)
                print(f"\n[Error] {error}\n" if error else f"\nGarland Open AI: {reply}\n")
                if error:
                    continue
            else:
                reply, error = openai_compatible_reply(
                    text, history, endpoint, api_key, model, temperature)
                print(f"\n[Error] {error}\n" if error else f"\nGarland Open AI: {reply}\n")
                if error:
                    continue
            history.append({"role": "user", "content": text})
            history.append({"role": "assistant", "content": reply})
            history = history[-history_limit:]
        return 0

    history = []  # In-session only — nothing is saved to disk.
    while True:
        try:
            user_text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if not user_text:
            continue
        if user_text == "/quit":
            print("Goodbye!")
            break
        if user_text == "/clear":
            history = []
            print("History cleared.")
            continue
        if user_text == "/help":
            print("Commands: /help, /clear, /quit")
            print("Demo mode: canned replies only.")
            print("Live: --ollama (local model) or --endpoint + --api-key.")
            continue

        if mode == "demo":
            reply = demo_reply(user_text, history)
            print(f"\nGarland Open AI: {reply}\n")
        elif mode == "ollama":
            reply, error = ollama_reply(user_text, history, ollama_url, model, temperature)
            if error:
                print(f"\n[Error] {error}\n")
                continue
            print(f"\nGarland Open AI: {reply}\n")
        else:
            reply, error = openai_compatible_reply(
                user_text, history, endpoint, api_key, model, temperature)
            if error:
                print(f"\n[Error] {error}\n")
                continue
            print(f"\nGarland Open AI: {reply}\n")

        history.append({"role": "user", "content": user_text})
        history.append({"role": "assistant", "content": reply})
        history = history[-history_limit:]  # Keep only the last exchanges.


if __name__ == "__main__":
    sys.exit(main())
