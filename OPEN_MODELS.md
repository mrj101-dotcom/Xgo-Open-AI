# Open Models — a guide for buyers

This pack does **not** include a model. You choose one. This guide explains
the options in plain language, and the honest limits.

## What is an "open model"?

An open model is a model whose weights are published openly, so you can
download it and run it on your own computer — instead of sending every
question to a big company's servers. Well-known open model families include
**Llama** (Meta), **Mistral**, **Phi** (Microsoft), **Qwen** (Alibaba) and
**Gemma** (Google). Names and licences change often — check the model's own
page before using it in a business.

## Option 1: Run a model locally with Ollama (recommended for this pack)

Ollama is a free tool that downloads and runs open models on your computer.

### Install Ollama

- **Mac / Windows:** download it from https://ollama.com and install it.
- **Linux:** run the install command shown on https://ollama.com
  (the site gives the current one-line command).
- After installing, Ollama usually runs in the background on
  `http://localhost:11434` — that is the address this pack uses by default.

### Pull a model

```bash
ollama pull llama3.2      # small, fast, good starting point
ollama pull mistral       # another popular general model
ollama pull phi3          # Microsoft's small model (if available)
ollama list               # see what you have downloaded
```

### Switch models, temperature, history and timeout

```bash
python3 open_ai.py --ollama
python3 open_ai.py --ollama --model mistral
python3 open_ai.py --ollama --model phi3
python3 open_ai.py --ollama --model llama3.2 --temperature 0.3
python3 open_ai.py --ollama --model mistral --history-limit 50
python3 open_ai.py --ollama --model llama3.2 --timeout 30
```

- `--model` — which model to talk to. Pull it first with
  `ollama pull <name>`. Examples: `llama3.2`, `mistral`, `phi3`.
- `--temperature 0.0-2.0` (default 0.7) — lower is more focused,
  higher is more varied.
- `--history-limit 2-100` (default 20) — how much conversation
  history is kept and sent with each question. Longer history
  gives the model more context, but uses more of its context
  window; 100 is the maximum.
- `--timeout N` (default 60s) — how long to wait for a reply
  before giving up. Connection timeout is always 10s.

### Summarise a file

```bash
python3 open_ai.py --file notes.txt
python3 open_ai.py --ollama --file notes.txt --model llama3.2
python3 open_ai.py --file notes.txt --message "What are the three main points?"
```

Demo mode gives a canned summary note (line/word counts and a
preview) — it is not a real summary. Live mode sends the file text
(up to 20,000 characters) to the model with your question.

### What you need for local models

- **Disk space:** a small model is roughly 2–5 GB; larger ones are much
  bigger. Check the size before you pull it.
- **RAM:** small models run on most modern computers; larger models need
  more RAM and will be slow (or will not run) on a weak machine.
- **Time:** the first reply can be slow while the model loads. Later
  replies are faster.

## Option 2: An OpenAI-compatible endpoint

Some providers host open models and offer an endpoint that speaks the
same format as OpenAI's chat API. If you use one:

1. Create an account with that provider yourself.
2. Get **your own** API key from them.
3. Run the assistant with your endpoint, key and model name:

```bash
python3 open_ai.py --endpoint https://example.com/v1 \
  --api-key YOUR_KEY --model your-model-name
```

Or set the key as an environment variable instead of typing it:

```bash
export OPENAI_API_KEY="YOUR_KEY"
python3 open_ai.py --endpoint https://example.com/v1 --model your-model-name
```

Never put a real key in source code, in a screenshot, or in a shared file.
Costs are whatever that provider charges you.

## Speed

- Demo mode is instant — no network, no artificial delays.- Live mode speed depends on the model and the buyer's computer
  or endpoint. Small local models (llama3.2, phi3) reply faster;
  large models are slower, and hosted endpoints depend on that
  provider. The default request timeout is 60s (connection 10s),
  changeable with `--timeout N`.
- This pack does not claim to be faster than ChatGPT / Grok.

## Quad mode

See QUAD.md. In short: `--quad` gives 4 perspectives (plan, list,
draft, explain) in demo mode. In live mode it is still one model
call — 4 live perspectives means 4 separate calls, with 4x the
compute. No 4x speed or capability claim.

## Honest limits — read this before you buy

- **Local open models are smaller and slower than frontier models.**
  They are useful for drafting, planning, lists and simple questions.
  They are **not** as capable as ChatGPT / GPT-5, Claude, or Grok on
  hard reasoning, long documents, or specialist knowledge — and this
  pack does not claim otherwise.
- **Answers vary a lot with the model you choose.** A small model will
  give shorter, simpler, sometimes wrong answers. A larger model is
  better but needs more RAM and disk.
- **Open models can invent facts.** Always check names, prices, dates,
  and promises before acting on an answer. Never let it invent a price,
  date, policy, or customer detail.
- **Model names, licences and availability change.** Check the model's
  own page for its licence and terms before using it in a business.
  Some open models have licence limits on commercial use.
- This pack is a **starter template**, not a finished product and not a
  hosted service. There is no support beyond this README and OPEN_MODELS.md.
