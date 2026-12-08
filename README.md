# Lumenpike call summarizer: evals

Lumenpike (lumenpikeai.com) summarizes customer call transcripts for its account managers.
This repo holds the summarizer and, step by step, the eval suite that decides whether a
prompt change ships.

This is a demo for Academind's Claude Certified Developer course; the concepts are the same
in any language Anthropic's SDKs serve. All companies, people and calls are made up.

## Run it

You need [uv](https://docs.astral.sh/uv/) and your own Anthropic API key:

```sh
export ANTHROPIC_API_KEY=your-key
uv run summarizer.py data/calls/c01-renewal-40-seats.txt summary-v4
uv run judge_1to10.py summary-v4
```

`config/production.json` names the prompt and model in production. `prompts/` holds every
prompt version: `summary-v3` is the last release, `summary-v4` a teammate's change.
`judge_1to10.py` is the teammate's check: it scores each summary from 1 to 10 and passes 7 or more.
Every call is logged with its request id, request and response in `logs/calls.jsonl`.

## The criteria and the test set

`criteria.py` names six criteria, each graded pass or fail on its own. `data/cases.json` is the
test set: common calls, edge cases and past failures, each with why it's there.

```sh
uv run test_set.py
```

## Graders and a calibrated judge

`graders.py` grades what code can decide: the three headings, every section filled, under
120 words. `judges.py` has one pass/fail judge per criterion code can't decide, each with its
rubric. `labels/reviewers.json` holds 40 summaries the team's reviewers labelled per criterion
(the labels, and the 16 archived summaries among them, are made up for this demo).
`calibrate.py` runs the judges on them and prints agreement and Cohen's kappa beside the old
1-to-10 judge's.

```sh
uv run calibrate.py
```

## A prompt change in CI

`run_eval.py` runs the whole test set with the prompt and model in `config/production.json`
and grades every summary on every criterion. `compare.py` compares that run with
`results/release.json`, the last release's run, criterion by criterion, and fails if any
criterion drops. `.github/workflows/eval.yml` does both on every pull request, with the key
in the `ANTHROPIC_API_KEY` Actions secret.

```sh
uv run run_eval.py results/candidate.json
uv run compare.py results/release.json results/candidate.json
```

## Regressions read case by case

`compare.py` names the cases where a dropped criterion went from pass to fail.
`show_case.py` opens one: the transcript and both summaries with what each didn't pass.
`summary-v5` is the prompt revised from those failures.

```sh
uv run show_case.py results/release.json results/candidate.json c06-billing-contact-change
```

## An incomplete summary traced to the parser

The summarizer sends the transcript as a document with citations on, so account managers can
see where each line comes from. The reply then arrives as many text blocks, after a thinking
block. `reply_text` in `claude.py` joins every text block. It used to keep only the first, which
cut summaries off mid-sentence. `logs/calls.jsonl` showed the model had returned the whole
summary. The call behind that complaint is now case `p07-empty-summary` in the test set.
