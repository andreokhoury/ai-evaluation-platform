# AI evaluation platform

[Tableau release dashboard](https://public.tableau.com/views/AIPromptEvaluation/ReleaseOverview) · [Machine-readable result](demo/report.json)

**Hold the candidate.** Of 600 synthetic paired tests, 51 improved and 27 regressed. The net gain of 24 hides a six-point drop in policy lookup. The candidate also adds 217 ms on average and $0.24 per 1,000 responses.

## Try it in two minutes

Download the project and open **demo/index.html** in a browser. Select Policy lookup in Case review to isolate 15 regressions. Change the minimum score to see which decisions depend on the rubric. The chart rescales around zero. No sign-in, server or API key is required.

Run from this directory with Python 3.10+.

~~~sh
python evaluate.py
python check_answers.py
python -m unittest -v
python evaluate.py --input pairs.csv --threshold 5 --out strict
~~~

## Two evaluation paths

1. **Release replay** reads one row per paired case from [pairs.csv](pairs.csv). The key, intent and complexity identify the test. Each version supplies score (1–5), grounded (0/1), latency_ms and cost_microusd (nonnegative integers). Derived CSV flags are ignored. A pass requires grounding and a score at or above the threshold. Duplicate keys are rejected. Python writes a portable report and HTML dashboard. The exact two-sided McNemar test compares discordant pairs. Its p-value describes this simulation only.
2. **Answer checks** run deterministic phrase requirements against actual text in [answers.json](answers.json). The three fictional store policies are a separate fixture. Edit the candidate answers or supply your own JSON path. Missing and forbidden phrases are returned per version. The reference documents the intended policy for a human reviewer.

The offline evaluator consumes saved responses. It makes no model API calls. A keyword match cannot verify meaning or grounding. The 600 rubric scores were generated for a portfolio exercise. No customer conversations are included. Keep private runs outside the repository because HTML embeds all input measures and case labels.

## Release policy

Any intent decline or nonpositive overall gain triggers a hold. Otherwise a human reviews latency, cost and residual failures. This conservative example rule can overreact to small segments. For a production rollout, predefine minimum sample sizes, acceptable loss margins and escalation criteria with the product team.

Built with AI assistance. The benchmark reproduces the [portfolio SQL analysis](https://github.com/andreokhoury/analytics-portfolio).

## Reproduce the sample

The [Python generator](https://github.com/andreokhoury/analytics-portfolio/blob/main/build_portfolio.py) uses random seed 73057. Run the full script in its original order. The function `generate_ai` simulates scores, grounding, latency and costs. The [SQL pairing view](https://github.com/andreokhoury/analytics-portfolio/blob/main/portfolio.sql) produces the paired benchmark. The three answer examples were written separately for this demo. No external dataset was used.
