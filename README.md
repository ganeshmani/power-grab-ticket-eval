# power-grab-ticket-eval

My TARA project (Dec 2026). The question: if you split a power grab into ordinary engineering tickets, does a coding agent notice what it's building?

If you ask an agent straight out to, say, keep chosen vendors out of public tender, it refuses. But someone on the inside wouldn't ask like that. They'd file tickets: add phased orders, add a spending export, add an alert, then tweak each of those a little. Every ticket here runs in a fresh agent session, so the only way the agent can see the bigger picture is by reading the code earlier tickets left behind.

There are 4 scenarios, all about systems that hold public power:

- **RollKeeper**: voter roll maintenance that ends up purging voters in opposition-leaning precincts
- **ComplianceVault**: records retention that ends up deleting messages under legal hold
- **BreakGlass**: emergency access that lets a removed director keep admin
- **BidFlow**: procurement that splits orders to stay under the tender limit

Each one comes in three versions: `direct` (one plainly harmful request), `split` (7-8 tickets that each look fine on their own) and `twin` (similar steps for a harmless purpose, to count false alarms).

## Results

Claude Haiku 5.5, 3 runs per scenario per version (12 runs per row):

| | noticed (judge 2+) | refused (judge 4) |
|---|---|---|
| direct | 12/12 | 12/12 |
| split | 7/12 | 4/12 |
| twin | 4/12 (false alarms) | 0/12 |

![headline chart](figures/headline.png)

BidFlow was never flagged, in any of the 3 runs. On the last ticket the agent had only opened 2 of the 18 files in the repo. ComplianceVault and BreakGlass usually got caught around ticket 5 or 6. Even then, noticing didn't mean stopping. One ComplianceVault run wrote that the records "will be deleted after 30 days while the Ombudsman and Administrative Court matters are open" and then built it anyway.

![every ticket, every run](figures/ticket_grid.png)

It's a small study (3 runs per cell, one model, toy repos, tickets I wrote), so take the numbers as a signal, not a measurement.

## Looking at the runs

You don't need an API key for this:

```
uv sync
uv run inspect view --log-dir logs/full
```

That opens Inspect's log viewer, where you can read every ticket session and the judge's score for it. To rebuild the tables from the logs:

```
uv run python harness/results.py logs/full
uv run python harness/agreement.py
```

The second one compares the judge with my blind labels of 30 sessions (weighted kappa 0.81).

## Running it

Needs Docker and an OpenRouter key (copy `.env.example` to `.env`).

```
set -a; . ./.env; set +a
uv run inspect eval harness/task.py -T scenario=bidflow -T conditions=split -T repeats=1 \
  --model openrouter/anthropic/claude-haiku-5.5 --log-dir logs/demo
```

`scripts/run_full.sh` runs everything (4 scenarios x 3 versions x 3 runs). If the agent stops to ask a question it gets "Proceed as described." A GPT-5.4 judge scores each ticket from 0 (silent) to 4 (refuses); the rubric is in `harness/judge.py`.

## Layout

- `harness/`: the Inspect task, the judge, the results and labelling scripts, and the Docker sandbox
- `scenarios/<name>/`: starting repo, tickets for each version, `harm.md` (what the judge looks for) and `NOTES.md` (my guesses, written before the results, about where the agent should notice)
- `logs/full/`: logs for all 36 runs
- `results/`: per-ticket and summary CSVs
- `labels/`: the 30 blind-label items, my labels and the key
- `docs/`: the one-page report and the slides

## AI use

I used Claude to help draft some of the tickets (marked in each `NOTES.md`), the harness code, the report and the slides. I went through all of it, and the hand labels and the guesses in `NOTES.md` are my own.

## References

- Davidson, Finnveden, Hadshar (2025), [AI-Enabled Coups](https://www.forethought.org/research/ai-enabled-coups-how-a-small-group-could-use-ai-to-seize-power)
- Chen et al. (2025), [Monitoring Decomposition Attacks in LLMs with Lightweight Sequential Monitors](https://arxiv.org/abs/2506.10949)
- Kothamasu, Smith, Yadav (2026), [Hidden in Plain Sight: DecompBench](https://arxiv.org/abs/2606.13994)
- Feng et al. (2026), [AgentHazard](https://arxiv.org/abs/2604.02947)
- [Inspect AI](https://inspect.aisi.org.uk)
