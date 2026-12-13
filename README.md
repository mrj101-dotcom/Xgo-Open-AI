# Xgo Open AI — Open-Source AI Assistant Starter

**Price: US$49 one-off — By Joel Garland — Xgo AI**

A simple personal AI assistant template that uses **open models** — models
you can run on your own computer, or connect through an OpenAI-compatible
endpoint you choose.

## What it is

`open_ai.py` is a small Python command-line assistant with four modes:

1. **Demo / offline (default)** — canned replies, no key, no network.
   Try it straight away, no setup.
2. **Ollama (local open model)** — talks to a model running on your own
   computer via Ollama at `http://localhost:11434`.
3. **OpenAI-compatible endpoint** — any server that speaks the OpenAI
   chat-completions format. You supply the endpoint and your own key.
4. **Google Gemini (hosted, Gemini 3 in v1.3.2)** — Google's model, with
   your own key from Google AI Studio (`--gemini`). See `GEMINI.md`.

It keeps a short conversation history **in the session only** — nothing is
saved to disk.

## Setup in 5 steps

1. **You need Python 3.8 or newer.** Check with `python3 --version`.
2. **(Optional, for live mode) Install the `requests` library:**
   `pip install requests` — demo mode works without it, live mode needs it.
3. **Unzip the pack and open the folder** in a terminal.
4. **Try demo mode first:** `python3 open_ai.py`
   Type `hello`, then `help me plan today`, then `/quit`.
5. **To go live, follow OPEN_MODELS.md** — install Ollama and pull a
   model, or point it at your own OpenAI-compatible endpoint (see below).

## How to run it

```bash
# Demo / offline — no key, no network
python3 open_ai.py

# Live, local open model via Ollama (Ollama must be running)
python3 open_ai.py --ollama
python3 open_ai.py --ollama --model llama3.2
python3 open_ai.py --ollama --model mistral
python3 open_ai.py --ollama --model phi3

# Change creativity: --temperature 0.0-2.0 (default 0.7)
# Lower = more focused, higher = more varied
python3 open_ai.py --ollama --model mistral --temperature 0.3

# Keep more history: --history-limit 2-100 (default 20, max 100)
python3 open_ai.py --ollama --history-limit 50

# Quicker / longer waits: --timeout in seconds (default 60)
python3 open_ai.py --ollama --timeout 30

# Summarise a text file — demo gives a canned summary note,
# live mode sends the file text to the model to summarise for real
python3 open_ai.py --file notes.txt
python3 open_ai.py --file notes.txt --message "What are the three main points?"
python3 open_ai.py --ollama --file notes.txt --model llama3.2

# Live, Google Gemini with your own key (Gemini 3 in v1.3.2 — see GEMINI.md)
export GEMINI_API_KEY="AIza..."
python3 open_ai.py --gemini
python3 open_ai.py --gemini --model gemini-3.8-flash --temperature 0.3

# Live, OpenAI-compatible endpoint you configure
python3 open_ai.py --endpoint https://example.com/v1 \
  --api-key YOUR_KEY --model your-model-name

# Use a config file instead of flags (copy config.example.json first)
cp config.example.json config.json
# ...edit config.json with your own endpoint / model, then:
python3 open_ai.py --config config.json
```

**Commands inside the chat:** `/help`, `/clear` (clear history), `/quit`.

## Try it — example

```bash
python3 open_ai.py --help      # show all options and exit
python3 open_ai.py --demo      # one demo exchange, no chat loop
python3 open_ai.py --message "hello"   # ask one question and exit
python3 open_ai.py --message "make a list"   # demo list reply
python3 open_ai.py --message "draft a message"  # demo draft reply
python3 open_ai.py --message "explain this simply"  # demo explain reply
python3 open_ai.py --file notes.txt  # demo summary note for a file
```

## Quad mode — 4 perspectives

```bash
python3 open_ai.py --message "help me plan today" --quad
python3 open_ai.py --demo --quad
```

Quad gives one question four angles: **plan, list, draft, explain**.
In demo mode all four are canned replies. In live mode quad is still
**one model call** — it does not run 4 models at once, and it does
not claim 4x speed or 4x capability. A buyer who wants 4 live
perspectives runs 4 separate calls (see QUAD.md for the exact
commands). That needs 4x the compute, so it is the buyer's choice
and cost, not a hidden feature.

## Speed — quicker response time

- **Demo mode is instant** — there is no network and no artificial
  delays; replies are canned and appear straight away.
- **Live mode speed depends on the model and on the buyer's computer
  or endpoint** — a small local model (llama3.2, phi3) is faster;
  a large model is slower, and a hosted endpoint depends on that
  provider and the internet connection.
- The default request timeout is now **60 seconds** (was 120s), with
  a 10-second connection timeout, and you can change it with
  `--timeout N` — for example `--timeout 30` for a quicker fail,
  or `--timeout 120` if a large model needs longer.
- This pack does **not** claim to be faster than ChatGPT / Grok.
  Speed here means demo mode is instant and live timeouts are
  shorter and adjustable — not a speed win over frontier models.

Example output (demo mode, no model connected):

```
Xgo Open AI — DEMO / offline mode (no model connected)
You: hello
Xgo Open AI: Hello! I'm Xgo Open AI, running in demo mode — no model is connected, so I'm using built-in replies.
```

The `history_limit`, `temperature` and `timeout` in
`config.example.json` are now actually used (history is trimmed to
that many messages, up to a maximum of 100; temperature is passed to
Ollama / the endpoint; timeout is the request timeout, default 60s).
You can also set them on the command line — `--history-limit 50`,
`--temperature 0.3`, `--timeout 30` — and the command line wins over
the config file. A bad value warns and falls back to the default
instead of crashing.

## Google Gemini — hosted live model (v1.3.2)

Google Gemini is a hosted frontier model. With **your own** API key
from Google AI Studio, this starter can use it as a live model
(`gemini-3.8-flash` by default; pro option `gemini-3-pro`) through Gemini's `generateContent`
endpoint at `https://generativelanguage.googleapis.com/v1beta`.
Full setup, the request shape, and the limits are in `GEMINI.md`.

No Gemini 5 exists as of Dec 2026 — latest is Gemini 3.8 Flash / Gemini 3 Pro. Updated Dec 2026.

What Gemini can do: multimodal text, image, audio, and video understanding, 1,048,576-token context, up to 64,000 tokens of output, and fast replies. Default `gemini-3.8-flash` ($0.75/$3.75 per 1M tokens intro, rising to $1.50/$7.50 after 31 Dec 2026); pro option `gemini-3-pro` ($1.25/$5.00, 2M context for paid customers); Gemini 3 Flash Preview ($0.50/$3.00, 1M context). What this starter does with it: the same
chat, file summary, and quad modes you already have — with Gemini as
the engine, when your own key is set. Without a key, the starter
still runs in offline demo mode, and the Ollama (local) path is
unchanged.

Honest limits: this starter does **not** beat Gemini on raw
capability, model size, or scale. Gemini is a far bigger system.
Xgo wins on being small, simple, readable, and yours — an offline
demo, a one-off price, no subscription, and the choice of local open
models, any OpenAI-compatible endpoint, or Gemini with your own key.
Live Gemini answers cost whatever Google charges under your account,
and they need the internet.

## What it does NOT do

- **It is NOT better than OpenAI / ChatGPT on raw capability.** This is
  stated plainly. Local open models are smaller, and their answers vary
  a lot with the model you choose. It is a starter template for using
  open models, not a frontier model.
- It does not send files, ask for passwords, make purchases, move money,
  or access email, calendar, or accounts.
- Demo mode is canned replies only — it cannot answer real questions.
- Live mode needs **your** Ollama install or **your** endpoint and
  **your** key. No key is included, and no key is stored in the code.
  Any costs are yours, with the provider you choose.
- It does not save conversation history to disk. When you quit, the
  history is gone.
- No guarantee of answers. Open models can invent facts — always check
  names, prices, dates, and promises before acting on an answer.

## Files in this pack

- `open_ai.py` — the assistant (standard library + `requests` if available)
- `GEMINI.md` — Google Gemini setup: endpoint, model, and honest limits
- `OPEN_MODELS.md` — guide to open models, Ollama setup, and limits
- `QUAD.md` — what quad mode is (4 perspectives) and is not (no 4x speed/capability)
- `README.md` — this file
- `config.example.json` — example config (endpoint, model, temperature).
  Copy it to `config.json` and edit it. **No real keys in it.**

## Buyer needs

- A computer with Python 3.8+.
- For live mode: Ollama installed locally (see OPEN_MODELS.md), or an
  OpenAI-compatible endpoint and their own API key.
- `pip install requests` for live mode (demo mode works without it).

## How Xgo compares with the big platforms — honestly

- **Simple:** single-file or standard-library code a buyer can read, edit, and run on their own computer. No hidden service, no black box, no 100-file install.
- **Offline demo, no subscription:** the demo runs with no account, no API key, and no internet connection. One-off price, no monthly fee, no per-message bill.
- **Yours to keep:** the files are the buyer's to run and change. No account to be locked out of, no platform change that takes a feature away overnight.
- **Honest limits, in writing:** every pack says what it does not do.

We do **not** claim to outperform Grok / xAI, OpenAI, Google Gemini, or any big platform on capability, speed, or scale. They are far bigger systems, built by far bigger teams. Xgo wins on being small, simple, readable, cheap, and yours.

## Future-proofing (v1.3.2 — Dec 2026)

- **Version:** 1.3.2. Python tools print it with `--version`; HTML products carry it in this README and in a comment at the top of the file.
- **New in v1.3.2:** Gemini 3 models in live mode (`--gemini`, default `gemini-3.8-flash`, pro option `gemini-3-pro`, your own `GEMINI_API_KEY` — see `GEMINI.md`); `config.example.json` `gemini` block now also has a `pro_model` setting (empty placeholder key only). Offline demo and Ollama paths unchanged.
- **How to run it:** python3 open_ai.py --demo (offline) or with Ollama for live local models. Run the demo first after any change — if the demo works, the product works.
- **How to update it:** Edit the files in this folder, re-run the demo / checks above, then re-zip the folder. Keep the price and the honest limits in this README the same unless you deliberately change them.
- **If a platform changes its API:** If a model provider changes its API: update the endpoint / model name in config.example.json, keep your key in an environment variable, never in code, and re-run --demo. Demo mode and the Ollama (local) path need no key and keep working even if a provider changes. See OPEN_MODELS.md for current open models.
- **No API keys included:** No key, token, password or account is included in this product. Any live connection needs the buyer's own key/token, kept in an environment variable or in their own config file — never in the code, and never shared.
- **What stays working:** The offline demo needs nothing from the internet and no account, so it keeps working even if a platform, a model provider or a browser changes. That is the part to re-test first.
