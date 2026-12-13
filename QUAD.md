# Quad mode — the 4x upgrade, explained honestly

Quad mode (`--quad`) is a **4-perspectives** upgrade. It is not 4x
speed, 4x capability, or 4 models running at once.

## What quad does

One question gets four angles, in this order:

1. **PLAN** — how to approach it
2. **LIST** — a short list to work from
3. **DRAFT** — a draft message you can copy and edit
4. **EXPLAIN** — the idea in plain words

```bash
python3 open_ai.py --message "help me plan today" --quad
python3 open_ai.py --demo --quad
```

In the interactive chat, run with `--quad` and every demo reply
gives all four perspectives.

## Demo mode vs live mode

- **Demo mode (default, no model):** quad gives 4 *canned*
  perspectives. They are built-in replies, not a real model's
  answers. It is useful for trying the format, and it is instant.
- **Live mode (`--ollama` or `--endpoint`):** quad is still **ONE
  model call**. The tool does not run 4 live models in one call —
  that would need 4x the compute, 4x the RAM / cost, and 4x the
  waiting. If a buyer wants 4 live perspectives, they run 4
  separate calls, for example one per model or one per angle:

```bash
python3 open_ai.py --ollama --model llama3.2 --message "plan my week"
python3 open_ai.py --ollama --model mistral  --message "list my week"
python3 open_ai.py --ollama --model phi3     --message "draft a message about my week"
python3 open_ai.py --ollama --model llama3.2 --message "explain my week simply"
```

That is 4 calls, 4x the compute — the buyer needs the hardware
(or the endpoint budget) for it. The tool says this on screen
whenever `--quad` is used in live mode.

## The other "4x" parts of this pack

- **4 model examples:** `llama3.2`, `mistral`, `phi3`, and any other
  OpenAI-compatible model the buyer configures. See OPEN_MODELS.md.
- **History capacity:** `--history-limit` goes from the default 20
  up to a maximum of 100 messages — that is 5x the default, not 4x,
  and it is stated as 100 here so nobody is misled. Longer history
  uses more of the model's context window.
- **4 demo reply types:** plan, list, draft, explain — the same
  four perspectives quad uses.

## What quad does NOT claim

- It does **not** make the model 4x faster. Demo mode is instant
  because it has no network; live speed depends on the model,
  the buyer's computer, and the endpoint.
- It does **not** make the model 4x smarter or 4x more capable.
  It does not beat OpenAI / ChatGPT on capability — see README.md.
- It does **not** run 4 models at once, and it does not hide that
  fact. The code, the on-screen notes, and this file all say so.
