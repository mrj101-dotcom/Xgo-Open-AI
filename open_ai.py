#!/usr/bin/env python3
"""
Xgo Open AI — Open-Source AI Assistant Starter
==================================================
A simple personal AI assistant template that uses OPEN models.

Modes:
  1. Demo / offline (default) — canned replies, no key, no network.
     Run:  python3 open_ai.py
     Demo replies are instant — there are no artificial delays.
  2. Ollama (local open model) — talks to a model running on your
     own computer via Ollama at http://localhost:11434
     Run:  python3 open_ai.py --ollama
           python3 open_ai.py --ollama --model llama3.2
           python3 open_ai.py --ollama --model mistral
           python3 open_ai.py --ollama --model phi3
  3. OpenAI-compatible endpoint — any server that speaks the
     OpenAI chat-completions format (a local server, a hosted
     open-model provider, etc.). You supply the endpoint and key.
     Run:  python3 open_ai.py --endpoint https://example.com/v1 \
               --api-key YOUR_KEY --model your-model-name
  4. Google Gemini (hosted) — Google's model, with YOUR key from
     Google AI Studio. Live use needs the buyer's own
     GEMINI_API_KEY. See GEMINI.md.
     Run:  python3 open_ai.py --gemini
           python3 open_ai.py --gemini --model gemini-3.8-flash

Extra features:
  --file FILE       Summarise a text file (demo gives a canned
                    summary note with word/line counts; live mode
                    sends the file text to the model to summarise).
  --temperature N   Creativity, 0.0–2.0 (default 0.7). Lower = more
                    focused, higher = more varied.
  --history-limit N Conversation history kept, 2–100 (default 20).
  --timeout N       Request timeout in seconds (default 60).
                    Demo mode has no network, so it is instant.
  --quad            Quad mode: in demo, one question gets 4 canned
                    perspectives (plan, list, draft, explain). In live
                    mode it is still ONE model call — see QUAD.md.
                    It does NOT make the model 4x faster or 4x smarter.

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
import re
import sys

VERSION = "1.3.2"

try:
    import requests
except ImportError:  # Clear fallback if requests is not installed.
    requests = None

DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_MODEL = "llama3.2"
DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"
GEMINI_PRO_MODEL = "gemini-3-pro"
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"

# Demo replies — canned, offline, no network at all, and instant.
# There are no artificial delays in demo mode.
DEMO_REPLIES = {
    "hello": (
        "Hello! I'm Xgo Open AI, running in offline mode — no model "
        "is connected, so I'm using built-in replies. Try asking me "
        "to help plan your day, draft a short message, or make a list."
    ),
    "plan": (
        "In offline mode I can: chat, help you plan, draft short messages, "
        "make simple lists, and explain things. Connect Ollama or an "
        "OpenAI-compatible endpoint to switch on live answers from a "
        "model you choose. Type /quit to stop, /clear to clear history."
    ),
    "list": (
        "Here is a list to get you started:\n"
        "  1. Pick one task and do it first\n"
        "  2. Reply to the most urgent message\n"
        "  3. Plan tomorrow in three short lines\n"
        "In live mode, ask for a list about your own topic and the "
        "model will make one for you."
    ),
    "draft": (
        "Here is a draft you can copy and edit:\n"
        "  'Hi, thanks for getting in touch. I can help with that — "
        "here is what I suggest next, and when I can do it.'\n"
        "In live mode, tell the model who it is for and what you want "
        "to say, and it will draft the full message for you."
    ),
    "explain": (
        "In offline mode I can only give a short, built-in explanation. "
        "Here is the idea in plain words: break the topic into three "
        "parts — what it is, why it matters, and what to do next. "
        "In live mode, ask 'explain [your topic] simply' and the "
        "model will explain it properly."
    ),
    "default": (
        "That's a good question. In offline mode I only have built-in replies, "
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
    """Pick a canned reply for demo/offline mode. Instant, no delays."""
    text = user_text.lower()
    # Word-boundary match for greetings: a plain "hi" substring check
    # wrongly matched "hi" inside "this", "think", etc.
    if re.search(r"\b(hello|hi|hey|g'day|gday)\b", text):
        return DEMO_REPLIES["hello"]
    if "list" in text:
        return DEMO_REPLIES["list"]
    if "draft" in text:
        return DEMO_REPLIES["draft"]
    if any(w in text for w in ("explain", "what is", "what does", "how does")):
        return DEMO_REPLIES["explain"]
    if any(w in text for w in ("plan", "today", "schedule", "message", "help")):
        return DEMO_REPLIES["plan"]
    if "thank" in text:
        return "You're welcome — happy to help."
    return DEMO_REPLIES["default"]


def demo_file_summary(file_path, file_text, question):
    """Canned summary note for --file in demo mode (instant, offline).

    This is NOT a real summary — it reports counts and a preview,
    and says plainly that a live model is needed for a real summary.
    """
    words = len(file_text.split())
    lines = file_text.count("\n") + (1 if file_text.strip() else 0)
    preview = file_text.strip()[:200].replace("\n", " ")
    return (
        f"Summary note for '{os.path.basename(file_path)}' — "
        f"this is NOT a real summary, because no model is connected.\n"
        f"  Lines: {lines} | Words: {words} | Characters: {len(file_text)}\n"
        f"  Starts with: {preview!r}\n"
        f"  Your question was: {question}\n"
        "In live mode (--ollama, or --endpoint), the model will read "
        "this file and summarise it for real."
    )


def demo_quad_reply(user_text):
    """Quad mode in demo: 4 canned perspectives on one question.

    Returns one string with four labelled sections — plan, list,
    draft, explain — all from the canned demo replies. This is
    4 perspectives, not 4 models and not 4x capability.
    """
    sections = [
        ("1. PLAN", DEMO_REPLIES["plan"]),
        ("2. LIST", DEMO_REPLIES["list"]),
        ("3. DRAFT", DEMO_REPLIES["draft"]),
        ("4. EXPLAIN", DEMO_REPLIES["explain"]),
    ]
    out = [f"Quad — 4 perspectives on: {user_text!r}"]
    out.append("(Offline mode: built-in replies only. Live mode runs one model call.)")
    for label, reply in sections:
        out.append(f"\n{label}\n{reply}")
    return "\n".join(out)


def read_text_file(file_path, max_chars=20000):
    """Read a text file for --file. Returns (text, error).

    Limits the text to max_chars so a huge file does not get sent
    to a model in full. Returns a clear error, not a crash, for a
    missing file, a directory, or an unreadable file.
    """
    if not os.path.exists(file_path):
        return None, f"Error: file not found: {file_path}"
    if not os.path.isfile(file_path):
        return None, f"Error: not a file: {file_path}"
    try:
        with open(file_path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError as e:
        return None, f"Error: could not read file {file_path}: {e}"
    if not text.strip():
        return None, f"Error: file is empty: {file_path}"
    if len(text) > max_chars:
        print(
            f"Note: file is {len(text)} characters; only the first "
            f"{max_chars} will be sent to the model.",
            file=sys.stderr,
        )
        text = text[:max_chars]
    return text, None


def ollama_reply(user_text, history, base_url, model, temperature=0.7, timeout=60):
    """Ask a local Ollama model. Returns (reply, error).

    Timeout is (connect, read): 10s to connect, then `timeout`
    seconds for the reply. Default total read timeout is 60s.
    """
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
            timeout=(10, timeout),
        )
    except requests.exceptions.ConnectionError:
        return None, (
            f"Could not reach Ollama at {base_url}. Is Ollama running? "
            "Start it, then pull a model, e.g. 'ollama pull llama3.2'. "
            "See OPEN_MODELS.md for the steps."
        )
    except requests.exceptions.Timeout:
        return None, (
            f"Ollama took too long to reply ({timeout}s). Try a smaller "
            "model, or raise the timeout with --timeout N."
        )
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


def openai_compatible_reply(user_text, history, endpoint, api_key, model, temperature=0.7, timeout=60):
    """Ask any OpenAI-compatible chat-completions endpoint.

    Timeout is (connect, read): 10s to connect, then `timeout`
    seconds for the reply. Default total read timeout is 60s.
    """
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
            timeout=(10, timeout),
        )
    except requests.exceptions.ConnectionError:
        return None, f"Could not reach the endpoint at {endpoint}. Check the URL."
    except requests.exceptions.Timeout:
        return None, (
            f"The endpoint took too long to reply ({timeout}s). "
            "Try again, or raise the timeout with --timeout N."
        )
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


def gemini_reply(user_text, history, model, api_key, temperature=0.7, timeout=60):
    """Ask Google Gemini (hosted) with the buyer's own key. Returns (reply, error).

    Live use needs the buyer's own GEMINI_API_KEY, obtained free from
    Google AI Studio (https://aistudio.google.com). No key is included
    in this pack. See GEMINI.md. Gemini's generateContent endpoint
    takes a contents list, not a messages list.
    """
    if requests is None:
        return None, (
            "The 'requests' library is not installed, so I can't reach "
            "Gemini. Install it with: pip install requests — then try again."
        )
    if not api_key:
        return None, (
            "No Gemini API key supplied. Set GEMINI_API_KEY or pass --api-key. "
            "Get your own key free from Google AI Studio — see GEMINI.md. "
            "Never put a real key in source code."
        )
    contents = []
    for m in history + [{"role": "user", "content": user_text}]:
        role = "model" if m.get("role") == "assistant" else "user"
        contents.append({"role": role, "parts": [{"text": m.get("content", "")}]})
    try:
        resp = requests.post(
            GEMINI_BASE_URL + "/models/%s:generateContent" % model,
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json",
            },
            json={"contents": contents,
                  "generationConfig": {"temperature": temperature}},
            timeout=(10, timeout),
        )
    except requests.exceptions.ConnectionError:
        return None, "Could not reach Gemini. Check your internet connection."
    except requests.exceptions.Timeout:
        return None, (
            f"Gemini took too long to reply ({timeout}s). "
            "Try again, or raise the timeout with --timeout N."
        )
    except requests.RequestException as e:
        return None, f"Error talking to Gemini: {e}"
    if resp.status_code == 400:
        return None, f"Gemini rejected the request (HTTP 400): {resp.text[:200]}"
    if resp.status_code in (401, 403):
        return None, "Gemini rejected the API key (HTTP %s). Check your key." % resp.status_code
    if resp.status_code != 200:
        return None, f"Gemini returned HTTP {resp.status_code}: {resp.text[:200]}"
    try:
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip(), None
    except (ValueError, KeyError, IndexError):
        return None, "Gemini replied in a format I didn't understand."


def main():
    parser = argparse.ArgumentParser(
        description="Xgo Open AI — open-model assistant starter (offline by default)."
    )
    parser.add_argument("--version", action="version", version="%(prog)s " + VERSION)
    parser.add_argument("--config", default="config.json",
                        help="Optional JSON config file (default: config.json if present)")
    parser.add_argument("--ollama", action="store_true",
                        help="Live mode: talk to a local Ollama model")
    parser.add_argument("--gemini", action="store_true",
                        help="Live mode: talk to Google Gemini (hosted) with "
                             "your own GEMINI_API_KEY from Google AI Studio. "
                             "Default model gemini-3.8-flash (pro option gemini-3-pro) — see GEMINI.md.")
    parser.add_argument("--ollama-url", default=None,
                        help="Ollama base URL (default: http://localhost:11434)")
    parser.add_argument("--endpoint", default=None,
                        help="OpenAI-compatible base URL, e.g. https://example.com/v1")
    parser.add_argument("--api-key", default=None,
                        help="API key for --endpoint (or set OPENAI_API_KEY)")
    parser.add_argument("--model", default=None,
                        help="Model name to use. Examples: llama3.2, mistral, "
                             "phi3 (Ollama: 'ollama pull <name>' first), or "
                             "gemini-3.8-flash (or gemini-3-pro) with --gemini. "
                             "Default: llama3.2, or the model in config.json.")
    parser.add_argument("--temperature", type=float, default=None,
                        help="Creativity 0.0-2.0 (default 0.7). Lower = more "
                             "focused, higher = more varied.")
    parser.add_argument("--history-limit", type=int, default=None,
                        help="Conversation history kept, 2-100 messages "
                             "(default 20). Longer history uses more of the "
                             "model's context; 100 is the maximum.")
    parser.add_argument("--timeout", type=float, default=None,
                        help="Request timeout in seconds (default 60). "
                             "Connection timeout is always 10s.")
    parser.add_argument("--file", default=None, metavar="PATH",
                        help="Read a text file and summarise it. Demo mode "
                             "gives a canned summary note (counts + preview); "
                             "live mode sends the file text to the model. "
                             "Use --message to ask a different question "
                             "about the file instead of summarising it.")
    parser.add_argument("--quad", action="store_true",
                        help="Quad mode: demo gives 4 canned perspectives "
                             "(plan, list, draft, explain) on one question. "
                             "Live mode is still one model call — see QUAD.md. "
                             "No 4x speed or 4x capability claim.")
    parser.add_argument("--demo", action="store_true",
                        help="Run one offline exchange (hello / plan today) and exit, no chat loop.")
    parser.add_argument("--message", default=None, metavar="TEXT",
                        help="Ask one question and exit (no interactive chat loop).")
    args = parser.parse_args()

    config = load_config(args.config)
    model = args.model or config.get("model") or DEFAULT_MODEL
    ollama_url = args.ollama_url or config.get("ollama_url") or DEFAULT_OLLAMA_URL
    endpoint = args.endpoint or config.get("endpoint") or ""
    api_key = args.api_key or os.environ.get("OPENAI_API_KEY") or config.get("api_key") or ""
    # Gemini (hosted) settings: model from --model, or the gemini block
    # in config.json, or gemini-3.8-flash. The key is never read from a
    # file with a real value in it — config.example.json leaves it empty.
    gemini_config = config.get("gemini") if isinstance(config.get("gemini"), dict) else {}
    gemini_model = args.model or gemini_config.get("model") or DEFAULT_GEMINI_MODEL
    gemini_api_key = (args.api_key or os.environ.get("GEMINI_API_KEY")
                      or gemini_config.get("api_key") or "")
    # Config values: honour them, safely. CLI flags win over config,
    # config wins over the defaults. history_limit is clamped to 2-100.
    if args.history_limit is not None:
        history_limit = args.history_limit
    else:
        try:
            history_limit = int(config.get("history_limit", 20))
        except (TypeError, ValueError):
            print("Warning: bad history_limit in config; using 20.", file=sys.stderr)
            history_limit = 20
    if history_limit < 2:
        print("Warning: history_limit below 2; using 2.", file=sys.stderr)
        history_limit = 2
    if history_limit > 100:
        print("Warning: history_limit above 100; using 100 (the maximum).",
              file=sys.stderr)
        history_limit = 100
    if args.temperature is not None:
        temperature = args.temperature
    else:
        try:
            temperature = float(config.get("temperature", 0.7))
        except (TypeError, ValueError):
            print("Warning: bad temperature in config; using 0.7.", file=sys.stderr)
            temperature = 0.7
    if not 0.0 <= temperature <= 2.0:
        print("Warning: temperature must be 0.0-2.0; using 0.7.", file=sys.stderr)
        temperature = 0.7
    # Request timeout: default 60s (was 120s), CLI wins over config.
    if args.timeout is not None:
        timeout = args.timeout
    else:
        try:
            timeout = float(config.get("timeout", 60))
        except (TypeError, ValueError):
            print("Warning: bad timeout in config; using 60.", file=sys.stderr)
            timeout = 60
    if timeout <= 0:
        print("Warning: timeout must be above 0; using 60.", file=sys.stderr)
        timeout = 60

    if args.ollama:
        mode = "ollama"
        print(f"Xgo Open AI — LIVE mode, Ollama at {ollama_url}, model '{model}'")
    elif args.gemini:
        mode = "gemini"
        model = gemini_model
        print(f"Xgo Open AI — LIVE mode, Google Gemini, model '{model}' (your own key)")
    elif endpoint:
        mode = "endpoint"
        print(f"Xgo Open AI — LIVE mode, endpoint {endpoint}, model '{model}'")
    else:
        mode = "demo"
        print("Xgo Open AI — offline mode (no model connected)")
        print("Tip: run with --ollama for a local open model, --gemini for")
        print("Google Gemini with your own key, or --endpoint for")
        print("an OpenAI-compatible endpoint. See README.md and OPEN_MODELS.md.")
    print(f"Settings: temperature {temperature}, history limit {history_limit}, "
          f"timeout {timeout:g}s (offline mode is instant — no network).")
    print("Type /help for commands, /quit to stop.\n")

    history = []  # In-session only — nothing is saved to disk.

    # --file: summarise a text file (or answer --message about it),
    # then exit. Demo mode gives a canned summary note; live mode
    # sends the file text to the model with the question.
    if args.file:
        question = (args.message.strip() if args.message and args.message.strip()
                    else "Please summarise this file in a few bullet points.")
        file_text, error = read_text_file(args.file)
        if error:
            print(error)
            return 1
        print(f"File: {args.file}")
        print(f"You: {question}\n")
        if mode == "demo":
            print(f"Xgo Open AI: {demo_file_summary(args.file, file_text, question)}\n")
            return 0
        prompt = f"{question}\n\n--- File contents ---\n{file_text}"
        if mode == "ollama":
            reply, error = ollama_reply(prompt, history, ollama_url, model,
                                        temperature, timeout)
        elif mode == "gemini":
            reply, error = gemini_reply(prompt, history, model, gemini_api_key,
                                        temperature, timeout)
        else:
            reply, error = openai_compatible_reply(
                prompt, history, endpoint, api_key, model, temperature, timeout)
        if error:
            print(f"[Error] {error}\n")
            return 1
        print(f"Xgo Open AI: {reply}\n")
        return 0

    # Non-interactive modes: --demo and --message. Useful for testing
    # and for buyers who want to try one question without a chat loop.
    # NOTE: check `is not None`, not truthiness — an empty --message ""
    # is falsy, and the old `or args.message` test let it fall through
    # to the interactive loop, where it waited on input() forever.
    if args.demo or args.message is not None:
        demo_texts = ["hello", "help me plan today"] if args.demo else [args.message]
        for text in demo_texts:
            if not text or not text.strip():
                print('Error: --message needs some text. Example: python3 open_ai.py --message "hello"')
                return 1
            print(f"You: {text}")
            if mode == "demo" and args.quad:
                reply = demo_quad_reply(text)
                print(f"\nXgo Open AI: {reply}\n")
            elif mode == "demo":
                reply = demo_reply(text, history)
                print(f"\nXgo Open AI: {reply}\n")
            elif mode == "ollama":
                if args.quad:
                    print("Quad note: live mode is ONE model call, not 4. "
                          "For 4 live perspectives, run 4 separate calls "
                          "(see QUAD.md) — that needs 4x the compute.")
                reply, error = ollama_reply(text, history, ollama_url, model,
                                            temperature, timeout)
                print(f"\n[Error] {error}\n" if error else f"\nXgo Open AI: {reply}\n")
                if error:
                    continue
            elif mode == "gemini":
                if args.quad:
                    print("Quad note: live mode is ONE model call, not 4. "
                          "For 4 live perspectives, run 4 separate calls "
                          "(see QUAD.md) — that needs 4x the compute.")
                reply, error = gemini_reply(text, history, model, gemini_api_key,
                                            temperature, timeout)
                print(f"\n[Error] {error}\n" if error else f"\nXgo Open AI: {reply}\n")
                if error:
                    continue
            else:
                if args.quad:
                    print("Quad note: live mode is ONE model call, not 4. "
                          "For 4 live perspectives, run 4 separate calls "
                          "(see QUAD.md) — that needs 4x the compute.")
                reply, error = openai_compatible_reply(
                    text, history, endpoint, api_key, model, temperature, timeout)
                print(f"\n[Error] {error}\n" if error else f"\nXgo Open AI: {reply}\n")
                if error:
                    continue
            history.append({"role": "user", "content": text})
            history.append({"role": "assistant", "content": reply})
            history = history[-history_limit:]
        return 0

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
            print("Offline mode: built-in replies only — try 'make a list', "
                  "'draft a message', or 'explain this simply'.")
            print("Live: --ollama (local model), --gemini (Google Gemini, "
                  "your own key — see GEMINI.md), or --endpoint + --api-key.")
            print(f"Model: {model} | temperature {temperature} | "
                  f"history limit {history_limit} | timeout {timeout:g}s")
            continue

        if mode == "demo":
            reply = (demo_quad_reply(user_text) if args.quad
                     else demo_reply(user_text, history))
            print(f"\nXgo Open AI: {reply}\n")
        elif mode == "ollama":
            if args.quad:
                print("Quad note: live mode is ONE model call, not 4 — see QUAD.md.")
            reply, error = ollama_reply(user_text, history, ollama_url, model,
                                        temperature, timeout)
            if error:
                print(f"\n[Error] {error}\n")
                continue
            print(f"\nXgo Open AI: {reply}\n")
        elif mode == "gemini":
            if args.quad:
                print("Quad note: live mode is ONE model call, not 4 — see QUAD.md.")
            reply, error = gemini_reply(user_text, history, model, gemini_api_key,
                                        temperature, timeout)
            if error:
                print(f"\n[Error] {error}\n")
                continue
            print(f"\nXgo Open AI: {reply}\n")
        else:
            if args.quad:
                print("Quad note: live mode is ONE model call, not 4 — see QUAD.md.")
            reply, error = openai_compatible_reply(
                user_text, history, endpoint, api_key, model, temperature, timeout)
            if error:
                print(f"\n[Error] {error}\n")
                continue
            print(f"\nXgo Open AI: {reply}\n")

        history.append({"role": "user", "content": user_text})
        history.append({"role": "assistant", "content": reply})
        history = history[-history_limit:]  # Keep only the last exchanges.


if __name__ == "__main__":
    sys.exit(main())
