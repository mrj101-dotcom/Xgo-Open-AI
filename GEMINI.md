# Google Gemini — using Gemini with this starter

**Version: 1.3.2 — December 2026**

This starter can use **Google Gemini** as a live-model option, with the
buyer's own API key. Gemini is Google's hosted model — it runs on
Google's servers, not on your computer. The offline demo still works
with no key and no internet connection, and the Ollama (local) path is
unchanged.

## What Gemini can do

- **Multimodal:** it can work with text and images together, not just text.
- **Long context:** it can take in very long documents and conversations
  in a single request.
- **Fast:** Gemini 3.8 Flash is built for quick replies at low cost — 1,048,576-token context, up to 64,000 tokens of output, and multimodal text, image, audio, and video input.
- It is a large hosted frontier model, so its answers are generally
  stronger than a small local model's — and its costs are yours, with
  Google, under your own account.

> No Gemini 5 exists as of Dec 2026 — latest is Gemini 3.8 Flash / Gemini 3 Pro. Updated Dec 2026.

## Models and pricing (Dec 2026)

- **Gemini 3.8 Flash** (default) — `gemini-3.8-flash`: 1,048,576-token
  context window, up to 64,000 tokens of output. Multimodal input: text,
  image, audio, and video. Intro pricing $0.75 / $3.75 per 1M tokens
  (input / output), rising to $1.50 / $7.50 after 31 Dec 2026.
- **Gemini 3 Pro** (pro option) — `gemini-3-pro`: the stronger model for
  harder tasks. $1.25 / $5.00 per 1M tokens (input / output), with a
  2M-token context window for paid customers.
- **Gemini 3 Flash Preview** — $0.50 / $3.00 per 1M tokens
  (input / output), 1M-token context.

## How this starter uses Gemini

1. Get your **own** API key from **Google AI Studio**
   (https://aistudio.google.com/app/apikey) — free to create, under
   your own Google account. No key is included in this pack.
2. Set it for that session only — never put it in a file or in code:
   ```
   export GEMINI_API_KEY="AIza..."
   python3 open_ai.py --gemini
   ```
   Or pass it for one run: `python3 open_ai.py --gemini --api-key "AIza..."`
   (the key is used for that run only and is never saved).
3. The starter calls Gemini's `generateContent` endpoint with your key:
   `POST https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent`
4. The model used is `gemini-3.8-flash` by default. Change it with
   `--model <name>` — for example the pro option `gemini-3-pro` —
   or in `config.json` under the `gemini` block (`pro_model`).
   The base URL is `https://generativelanguage.googleapis.com/v1beta`.

```bash
# Live, hosted Gemini with your own key
python3 open_ai.py --gemini
python3 open_ai.py --gemini --model gemini-3.8-flash --temperature 0.3
python3 open_ai.py --gemini --file notes.txt
python3 open_ai.py --gemini --message "help me plan today"
```

Example request shape (what the starter sends):

```json
{
  "contents": [
    {"role": "user", "parts": [{"text": "Hello"}]}
  ],
  "generationConfig": {"temperature": 0.7}
}
```

The key is sent in the `x-goog-api-key` header. Only your question
(and, with `--file`, the file text you choose to send) goes to Google.

## Example config

Copy `config.example.json` to `config.json` and edit it. The Gemini
section is a placeholder only — the `api_key` is always empty here:

```json
"gemini": {
  "api_key": "",
  "model": "gemini-3.8-flash",
  "pro_model": "gemini-3-pro",
  "endpoint": "https://generativelanguage.googleapis.com/v1beta"
}
```

**Never put a real key in a config file.** Set `GEMINI_API_KEY` in your
environment instead, or pass `--api-key` for one run.

## Honest limits

- **This starter does not beat Gemini on raw capability, model size, or
  scale.** Gemini is a far bigger system, built by a far bigger team.
  What this starter offers is a small, simple, readable template you
  own: an offline demo with no subscription, a one-off price, and the
  choice of local open models, any OpenAI-compatible endpoint, or
  Gemini — with your own key.
- Live answers cost whatever Google charges under your account. Check
  Google's pricing and set a spending limit before you use it a lot.
- Gemini needs the internet. Without a key (or without a connection),
  the starter runs in offline mode with built-in replies.
- Answers can be wrong. Check anything important — health, money, or
  legal matters — with a professional. Open models and hosted models
  can both invent facts.
- Keep your key secret. Never paste it into a chat, email, or a shared
  file. Never commit it to GitHub. If a key leaks, revoke it in Google
  AI Studio and make a new one.
