# nabu-internet-tools

A Home Assistant custom integration that registers an **LLM API** of curated internet tools, so your conversation agent (Ollama, Anthropic, OpenAI, anything that consumes `llm_hass_api`) can answer questions Home Assistant entities don't cover.

Out of the box, your HA assistant only knows about your house — the lights, the litter robot, the temperature in the den. Ask it "what's the forecast tomorrow" or "who's Kai Ryssdal" and it stalls. This integration plugs that gap without giving the LLM the keys to the open internet — every capability is a vetted, narrow tool the user opts into.

## What's in the box (v0.1)

| tool | what it does | backend |
|---|---|---|
| `get_weather_forecast` | Multi-day forecast for any location (or your home zone). Daily highs, lows, conditions, precipitation. | [open-meteo](https://open-meteo.com) — free, no key, no signup |
| `wikipedia_lookup` | Short factual summary on any topic. Suggests near-matches when there's no direct hit. | Wikipedia REST API |
| `web_search` | Returns top result snippets from your own SearXNG instance. Opt-in, requires URL. | [SearXNG](https://docs.searxng.org/) (yours) |
| `consult_advanced_model` | Lets the local model delegate hard questions (nuanced reasoning, writing help, code, deep factual queries) to Claude. Opt-in, requires Anthropic key. Forced to short, voice-ready replies. | [Anthropic Messages API](https://docs.anthropic.com/) (your key, defaults to Claude Haiku 4.5) |

More planned: `get_news_headlines`, `get_time_in`, `convert_units`. PRs welcome.

### About `consult_advanced_model`

The pattern: keep your local model in charge for the common cases (Home Assistant control, simple Q&A, the other tools above) and let it *escalate* when the user asks something it isn't equipped for. The tool is described to the LLM with explicit guidance on when to use it — and the remote response is constrained by a brief, voice-friendly system prompt so the result reads cleanly when spoken.

Practical defaults: Haiku 4.5, `max_tokens=250`, system prompt forcing 1-2 sentence answers, no markdown. A typical voice escalation runs on the order of a tenth of a cent. To enable, paste an Anthropic API key in the integration's options and tick `consult_advanced_model` in the enabled-tools list.

## Install

Until this lands in HACS default repos, add as a custom repository:

1. HACS → ⋮ → Custom repositories → add `https://github.com/kaibae19/nabu-internet-tools` (category: Integration).
2. Install "Nabu Internet Tools" from HACS.
3. Restart Home Assistant.
4. Settings → Devices & Services → Add Integration → "Nabu Internet Tools".
5. Optionally set your SearXNG URL and pick which tools to enable.

### Wire it into your LLM agent

The integration registers a new LLM API with id `nabu_internet_tools`. In your conversation agent config (e.g. the Ollama integration's conversation subentry), the `llm_hass_api` field accepts a list — add ours alongside `assist`:

```yaml
llm_hass_api:
  - assist
  - nabu_internet_tools
```

In the UI, this is a multi-select dropdown labeled "Control Home Assistant" or similar — both should be checked.

## Design

- **Local-first defaults.** Weather and Wikipedia don't require any account or API key — they hit public, free endpoints. Web search is opt-in and routes through SearXNG, an instance you run.
- **Opt-in per tool.** The integration's options page is a list of checkboxes — disable anything you don't want the LLM to call.
- **Narrow tools, not freeform internet.** Each tool has a specific job with a structured return value. The LLM doesn't get a generic "fetch this URL" — that's where data leaks live.
- **Clean composition with Assist.** Your existing entity-control tools still work. The LLM picks the right tool for the question and falls back to general knowledge for the rest.

## Caveats

- **Open-meteo geocoding** is decent but not perfect — ambiguous place names ("Springfield") get whichever the API ranks first, and US "City, State" patterns like "Santa Clara, CA" sometimes return zero hits (drop the state for those, or just say "home"). The home-zone fallback handles the common case ("what's the forecast" → uses your HA latitude/longitude).
- **Wikipedia** sometimes returns disambiguation pages instead of summaries. The tool falls back to suggestions when the lookup misses entirely, but the LLM may need to re-call with a more specific topic.
- **SearXNG must be reachable from your HA host.** If you run SearXNG in a container bound to `127.0.0.1:8888`, HA (commonly a separate VM/container) can't reach it — expose to the LAN (`0.0.0.0:8888`) or run an additional instance on a routable address.
- **SearXNG must have JSON output enabled** (`search.formats: ["json"]` in its `settings.yml`).

## License

MIT — see [LICENSE](LICENSE).
