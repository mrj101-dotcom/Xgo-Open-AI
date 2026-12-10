# Garland Open AI — Open-Source AI Assistant Starter

**Price: US$49 one-off — By Joel Garland — Garland AI**

A simple personal AI assistant template that uses **open models** — models
you can run on your own computer, or connect through an OpenAI-compatible
endpoint you choose.

## What it is

`open_ai.py` is a small Python command-line assistant with three modes:

1. **Demo / offline (default)** — canned replies, no key, no network.
   Try it straight away, no setup.
2. **Ollama (local open model)** — talks to a model running on your own
   computer via Ollama at `http://localhost:11434`.
3. **OpenAI-compatible endpoint** — any server that speaks the OpenAI
   chat-completions format. You supply the endpoint and your own key.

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

# Live, OpenAI-compatible endpoint you configure
python3 open_ai.py --endpoint https://example.com/v1 \
  --api-key YOUR_KEY --model your-model-name

# Use a config file instead of flags (copy config.example.json first)
cp config.example.json config.json
# ...edit config.json with your own endpoint / model, then:
python3 open_ai.py --config config.json
```

**Commands inside the chat:** `/help`, `/clear` (clear history), `/quit`.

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
- `OPEN_MODELS.md` — guide to open models, Ollama setup, and limits
- `README.md` — this file
- `config.example.json` — example config (endpoint, model, temperature).
  Copy it to `config.json` and edit it. **No real keys in it.**

## Buyer needs

- A computer with Python 3.8+.
- For live mode: Ollama installed locally (see OPEN_MODELS.md), or an
  OpenAI-compatible endpoint and their own API key.
- `pip install requests` for live mode (demo mode works without it).
