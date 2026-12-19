# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A quiet personal finance agent that watches card spending tiers and savings goals, and speaks up only when it matters. Intended to be built with LangChain Deep Agents.

**Current state:** only the domain data exists. `main.py` is a stub, `dependencies` in `pyproject.toml` is empty, and nothing loads the JSON/YAML files yet. No tests, linter, or build system are configured.

## Commands

Python 3.12+ (pinned in `.python-version`).

```bash
uv run main.py
```

Copy `.env.example` to `.env` for the Anthropic API key and LangSmith tracing settings.

## Data model

Behavior is meant to be driven by two kinds of data, joined by ID. All of it is fake demo data; comments and display names are in Korean, keys and IDs in English.

- `data/card_rules.json`: card products (`cards`) and the shared category vocabulary (`categories`, ID to Korean label).
- `profiles/<user_id>.yaml`: one persona each. `cards` refers to keys in `card_rules.json`; `performance_tracking.target_tier` refers to a tier `id` on those cards; `protected_categories` and `reduction_history[].category` use the shared category IDs.

### Card rule semantics

- The earning tier is chosen by the **previous** calendar month's qualifying spend (`min_prev_month_krw`). Below the lowest tier, nothing is earned.
- `excluded_from_performance` (doesn't count toward the tier) and `excluded_from_earn` (earns no points) are separate lists, even though they currently match on both cards.
- Refunds reduce qualifying spend; overseas purchases count at the settled KRW amount.
- On `card_a`'s `plus` tier, the 5% bonus rate replaces the base 1.5% rather than adding to it. The 10,000-point monthly cap is interpreted as applying only to the extra 3.5%p. The file marks this interpretation as a guess still to be confirmed.

### Profile semantics

These fields are the rules for when the agent speaks and what it may suggest:

- `priority`: `savings_first` or `benefits_first`. With `savings_first`, stay silent when reaching an earning tier would take extra spending, even if the gap is small and the month is about to end.
- `performance_tracking.enabled: false` means never mention earning tiers at all.
- `protected_categories`: never suggest cutting these.
- `reduction_history`: past cuts cap the size of new suggestions. With no history, stay within 10%.
- `savings_goal.monthly_target_krw` is derived from the goal; don't edit it directly.
- `thresholds`: minimum conditions for speaking up (e.g. savings shortfall of at least 10% of the monthly target).
- `notifications.max_per_week`: `null` means unlimited. `channel` is `console` or `telegram`.

`minji` is the main demo persona. `junho` is the personalization control, with deliberately contrasting settings, and also covers the card recommendation scenario through `card_b`. When changing the profile schema, update both.

`junho` holds both cards so the agent can recommend which one to use. `target_tier: plus` refers to `card_a`; `card_b` defines only `base`.

## Evaluation data

`scripts/generate_data.py` writes `data/transactions/<user_id>.csv` from random `HABITS` (fixed seed) plus hand-placed `SCENARIOS`. `events/eval_month.jsonl` holds the labelled December 2026 events.

- Labels depend on exact `tx_id`s and amounts. Changing `HABITS`, `SCENARIOS`, or the seed invalidates them.
- The agent may see only `id`, `user_id`, `at`, `trigger`, and `tx_id`. `expected`, `topic`, and `reason` are for scoring. It must judge using only transactions up to and including `at`.
- Don't repeat an alert already given; some `silent` labels depend on an earlier `speak` in the same file.
- Most labels are `silent`, so score missed alerts and unnecessary alerts separately rather than using accuracy alone.
