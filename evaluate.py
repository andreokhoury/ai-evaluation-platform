"""Offline paired release evaluation. Only the rubric scores and grounding flags are trusted."""
import argparse
import csv
import json
from collections import Counter
from math import comb
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).parent
VERSIONS = ('baseline', 'candidate')


def load(path):
    seen = set()
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            key = row['case_id'].strip()
            if not key or key in seen or not row['intent'].strip() or not row['complexity'].strip():
                raise ValueError(f'Invalid or duplicate case at line {line}')
            seen.add(key)
            item = dict(id=key, intent=row['intent'].strip(), level=row['complexity'].strip())
            for version in VERSIONS:
                values = [int(row[version + '_' + field]) for field in
                          ('score', 'grounded', 'latency_ms', 'cost_microusd')]
                score, grounded, latency, cost = values
                if score not in range(1, 6) or grounded not in (0, 1) or min(latency, cost) < 0:
                    raise ValueError(f'Invalid measurement at line {line}')
                item[version] = values
            yield item


def passes(values, threshold):
    return int(values[0] >= threshold and values[1] == 1)


def exact_p(wins, losses):
    """Two-sided exact McNemar test, conditional on discordant pairs."""
    n = wins + losses
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(wins, losses)+1)) / 2**n)


def summarize(rows, threshold):
    if not rows:
        raise ValueError('Empty benchmark')
    counts = Counter(tuple(passes(r[v], threshold) for v in VERSIONS) for r in rows)
    wins, losses = counts[0, 1], counts[1, 0]
    return dict(n=len(rows), baseline=counts[1, 1]+losses, candidate=counts[1, 1]+wins,
                wins=wins, losses=losses, change_pp=100*(wins-losses)/len(rows),
                p_value=exact_p(wins, losses),
                extra_ms=mean(r['candidate'][2]-r['baseline'][2] for r in rows),
                extra_usd_per_1k=mean(r['candidate'][3]-r['baseline'][3] for r in rows)/1000)


def report(rows, threshold):
    overall = summarize(rows, threshold)
    groups = {i: summarize([r for r in rows if r['intent']==i], threshold)
              for i in sorted({r['intent'] for r in rows})}
    declines = [i for i, g in groups.items() if g['change_pp'] < 0]
    return dict(threshold=threshold, overall=overall, intents=groups, declines=declines,
                decision='HOLD' if declines or overall['change_pp'] <= 0 else 'REVIEW')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, default=ROOT/'pairs.csv')
    parser.add_argument('--out', type=Path, default=ROOT/'demo')
    parser.add_argument('--threshold', type=int, choices=range(1, 6), default=4)
    args = parser.parse_args()
    rows = list(load(args.input))
    result = report(rows, args.threshold)
    args.out.mkdir(exist_ok=True, parents=True)
    (args.out/'report.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    data = json.dumps(dict(rows=rows, report=result), ensure_ascii=True).replace('<', r'\u003c')
    page = (ROOT/'dashboard.html').read_text(encoding='utf8').replace('/*DATA*/', data)
    (args.out/'index.html').write_text(page, encoding='utf8')
    print(result['decision'], result['overall'])


if __name__ == '__main__':
    main()
