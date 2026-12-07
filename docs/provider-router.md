# Provider router: build vs LiteLLM

Decision: plain code (scripts/router.py, 98 lines, standard library only, config in config/providers.json).

Facts (measured by us on 2026-12-07 in a fresh venv, our own measurement): `pip install litellm` took 28 s, installed 66 packages, 384 MB.
Source facts: litellm 1.112.3 is MIT licensed with about 30 declared dependencies (https://pypi.org/project/litellm/, page current at fetch time, 2026-12-07).
LiteLLM Router does provide ordered fallbacks, retries and per-deployment cooldowns (https://docs.litellm.ai/docs/router/learn/reliability, undated). Its default cooldown is 5 s and failure counts are kept in memory per process (same page). Our providers rate-limit on minute and day windows, so the cooldown comes from Retry-After or our own backoff (5 s doubling to 300 s).

Why plain code (judgment, labeled): our surface is two HTTP APIs (Gemini generateContent and OpenAI-compatible chat/completions, which also covers Groq, NVIDIA and most new providers). The runner is a 2-core machine that starts clean every run, so a 384 MB dependency tree adds install time and supply-chain surface for no routing feature we need. If we later need many provider formats, switch Router.chat to call LiteLLM; the interface (messages in, text and provider name out) stays.

Behaviour (tested in scripts/test_router.py, simulated failures, no network):
1. Ordered providers; disabled ones and ones without a key env var are skipped.
2. Full message history resent to each provider tried.
3. 429/408/5xx/timeouts/network errors/empty or non-JSON answers fall to the next provider; 400/401/403/404 cool that provider for 15 min.
4. Retry-After honoured; otherwise exponential cooldown, reset on success.
5. Every answer logs the provider, model and number of messages resent.
6. Callers keep their own quality gates (claims, copy, word count, hook). A caller-side rejection can be passed as validate().
Add a provider: add one entry to config/providers.json and the key as an Actions secret. Groq is present but disabled until a GROQ_API_KEY secret is approved.
