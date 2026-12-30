# Jidi · A Living Benchmark for Continuous Multi-Agent Reinforcement Learning Evaluation

**AAMAS 2027 Findings** · [Download the paper companion](https://github.com/AliceBruce/jidiplatform/releases/tag/aamas-2027) · [Technical appendix](appendix.pdf) · [Data dictionary](data/README.md) · [Evaluation protocol](docs/protocol.md)

A Snake 3v3 policy moved from 13th to 7th while its mean score fell from 0.91 to just under 0.50. The policy stayed the same. Its opponents changed.

[Jidi](http://jidiai.cn/) is a community platform where new submissions become potential opponents. This project studies two questions. Which opponents should determine today's rankings? How can we tell whether a policy has improved since its last submission?

![Two comparisons on Jidi. Keep the target policies fixed to compare ranking pools. Keep the reference opponents fixed to compare a user's revisions.](docs/living-benchmark.png)

*Figure 1. An evolving opponent pool supports current rankings. Shared reference opponents make successive submissions comparable.* [Draw this figure](figures/figure1.py)

## What we found

1. **Changing the pool can reorder the same targets.** Rank and score can move in opposite directions.
2. **The choice of reference matters.** In Integrated, changing the weights of two periods reversed the preferred pool on the same matches.
3. **Initial disagreement and aging are different measurements.** Stronger cyclic payoffs increased mean initial disagreement in all eight replay environments. They increased its subsequent growth in four.
4. **A score change depends on who played.** For 15 of 19 users the estimate was more favorable against shared opponents. The two estimates agreed in direction for 16 users.

## Explore the data

Jidi recorded 11.16 million match records across a platform with 109 environments. This repository contains the **derived inputs for each study**. The [evidence index](docs/data-sources.md) identifies the selected cohorts, aggregations and checks that require restricted records.

| Research question | Data | Experiments | Paper |
|---|---|---|---|
| How does the population of submissions evolve? | [Platform](data/platform/) | [Activity and timing](experiments/platform/README.md) | §3, Fig. 2 |
| Which opponent pool best represents the population of interest? | [Ranking](data/ranking/) | [Controlled pools](experiments/ranking/README.md) · [Historical periods](experiments/ranking/periods/README.md) | §4, Tables 2–3 |
| How much of the payoff structure is cyclic? | [Payoff matrices](data/non_transitivity/) | [Hodge decomposition](experiments/non_transitivity/README.md) · [Elo](experiments/non_transitivity/elo/README.md) | §5, Fig. 3 |
| Does a frozen pool lose agreement over time? | [Replay](data/aging/) | [Paired replay](experiments/aging/README.md) | §5, Table 4, Fig. 4 |
| Did a revision improve against the same opponents? | [Paired changes](data/progress/) | [Within-user evaluation](experiments/progress/README.md) | §§6–7, Fig. 5 |

## Quick start

Download the [AAMAS 2027 source ZIP](https://github.com/AliceBruce/jidiplatform/archive/refs/tags/aamas-2027.zip) and open the extracted folder. To try the worked examples, run the following command with Python 3.12. It uses only the standard library.

```sh
python check_examples.py
```

To repeat the full study, create an environment and install the pinned dependencies. The analysis then runs offline on CPU.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python reproduce.py
```

Look for **PASS Jidi reproduction including five figures.** Open `outputs/figures/` for PDF and SVG files. The [reproduction guide](docs/reproduction.md) maps each result to a command and explains the [checks](tests/verify.py). To adapt the comparisons to another benchmark, start with the [protocol](docs/protocol.md).

## Citation and reuse

Ruizhi Zhang, Sa Wu, Qirui Mi, Chen Wang, Shu Lin and Haifeng Zhang. 2027. *Jidi: A Living Benchmark for Continuous Multi-Agent Reinforcement Learning Evaluation*. AAMAS 2027 Findings.

[Citation metadata](CITATION.cff) · [MIT license for code](LICENSE) · [CC BY 4.0 for derived data and exclusions](DATA-LICENSE.md) · [Research tools](docs/ai-methods.md) · [Study revisions and corrections](docs/changes.md)
