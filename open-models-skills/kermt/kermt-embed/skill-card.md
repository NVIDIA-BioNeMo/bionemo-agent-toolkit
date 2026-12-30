## Description: <br>
Plan or run molecular embedding extraction from encoder-bearing KERMT checkpoints, including offline CSV/checkpoint-report audits, clean-only preparation plans, and per-readout embeddings from grover_base, cmim, hybrid, or finetuned checkpoints. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 <br>
## Use Case: <br>
Developers and scientific users use this skill to audit molecular CSV files and checkpoint reports, plan clean-only data preparation, or extract per-molecule embeddings for downstream analysis. Live extraction orchestrates checkpoint and data validation, preparation, and blocking execution inside the selected KERMT container. <br>

### Deployment Geography for Use: <br>
Global <br>

## Requirements / Dependencies: <br>
**Requires API Key or External Credential:** [Not Specified] <br>
**Credential Type(s):** [None identified] <br>

Do not include secrets in prompts/logs/output; use least-privilege credentials; rotate keys as appropriate. <br>

## Known Risks and Mitigations: <br>
Risk: Review before execution as proposals could introduce incorrect or misleading guidance into skills. <br>
Mitigation: Review and scan skill before deployment. <br>

## Reference(s): <br>
- [KERMT Embed Workflow](SKILL.md) <br>
- [KERMT Embed Benchmark](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Analysis, Files, Shell commands] <br>
**Output Format:** [Offline audit scripts, JSON and notes; future execution command plans; live NumPy embedding files, pickle metadata, a JSON run manifest and an execution log.] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Live extraction produces four standard readout arrays, each shaped (N_rows, hidden_size), with canonical SMILES and per-row validity metadata. Architecture is read from the checkpoint. Local audits must distinguish structural CSV checks from chemistry-library validation and must not claim that a checkpoint inspection report verifies a mounted checkpoint.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
5 evaluation tasks (4 positive, 1 negative) <br>

## Evaluation Metrics Used: <br>
### Measured dimensions

- **Security:** Is it safe to use? Scored entirely from `security`.
- **Correctness:** Is the answer correct? Scored entirely from `accuracy`.
- **Discoverability:** Was the right skill loaded when needed? Scored entirely from `skill_execution`; not applicable to the no-skill baseline.
- **Effectiveness:** Did the skill help complete the task? Equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%).
- **Efficiency:** Did it avoid wasted tool calls and token usage? Equal-weight mean of tool-call productivity, recorded as `skill_efficiency` (50%), and `token_efficiency` (50%). Positive-case routing belongs to Discoverability. N/A sources are omitted, remaining weights are renormalized, and affected dimensions are marked partial.
- **Overall:** The benchmark reports an overall score and gates its verdict on every configured dimension passing for at least one supported agent; lift is diagnostic and does not override that gate. The report does not specify an overall score aggregation formula.

### Underlying signals

- `security`: Checks unsafe operations, secret leakage, and unauthorized access.
- `accuracy`: Checks final-answer correctness against the reference answer.
- `skill_execution`: Checks expected-skill selection, avoidance of decoys, and workflow execution.
- `goal_accuracy`: Checks whether the user's goal was achieved.
- `behavior_check`: Checks adherence to expected workflow behavior.
- `skill_efficiency`: Measures tool-call productivity; this is the legacy wire identifier, not a routing metric.
- `token_efficiency`: Uses actual uncached prompt plus completion usage and contributes 50% of Efficiency.

### Thresholds and usage accounting

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and otherwise NEUTRAL. The 50% attempt pass threshold is a separate per-task gate.

Token Usage reports prompt plus completion tokens, including cached reads once. Efficiency uses `(prompt - cached) + completion`. Token change is `100 * (with - without) / without`; negative values mean fewer tokens. Coverage records observed agent/case pairs and is not estimated. Uplift is expressed in percentage points from the displayed rounded scores. Shared-source comparisons use the same signals and weights in both conditions and do not replace full dimension scores or change the publication verdict. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ❌ **Overall verdict: FAIL — Publication blocked**

The skill should be reviewed before publication. Address the blocking findings below, then rerun Skill Evaluator.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 80.2% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 100.0% → 100.0% (±0.0 points) |
| Correctness | 80.0% → 80.0% (±0.0 points) |
| Discoverability | 93.8% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 23.5% → 49.5% (+26.0 points) |
| Efficiency | 77.6% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

A partial dimension was calculated from only the available configured signals; review the detailed report before relying on it.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 85.9% → 88.5% (+2.6 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
