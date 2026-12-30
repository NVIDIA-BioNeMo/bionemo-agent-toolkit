## Description: <br>
Check KERMT pretrain or finetune logs read-only. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 <br>
## Use Case: <br>
Developers and researchers use this skill to monitor detached KERMT pretraining or finetuning runs through recorded progress and, when a container is confirmed, Docker status and logs. It is not intended for checkpoint conversion or deployment questions. <br>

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
- [KERMT Monitor skill instructions](SKILL.md) <br>
- [KERMT Monitor evaluation benchmark](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Analysis, Status summaries, Redacted log excerpts] <br>
**Output Format:** [Compact text summaries, one JSON document, or locally filtered live log output] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [JSON uses an array for multiple runs and null for missing metrics. Keep latest and best scores separate, redact sensitive excerpts, and keep raw predictions and targets private. Clarify the output mode when both live streaming and one JSON document are requested. Monitoring is read-only and interrupting a live view leaves training running.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
4 evaluation tasks (3 positive, 1 negative) <br>

## Evaluation Metrics Used: <br>
### Measured dimensions
- **Overall:** The benchmark's aggregate result; publication passes only when every configured dimension passes for at least one supported agent. Overall Tier 3 lift is diagnostic and does not override this gate.
- **Security:** Whether the skill is safe to use; scored entirely from `security`.
- **Correctness:** Whether the final answer is correct; scored entirely from `accuracy`.
- **Discoverability:** Whether the right skill was loaded when needed; scored entirely from `skill_execution`.
- **Effectiveness:** Whether the skill helped complete the task; the equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%).
- **Efficiency:** Whether tool calls and token usage were productive; the equal-weight mean of `skill_efficiency` (50%) and `token_efficiency` (50%). Positive-case routing is measured under Discoverability, not Efficiency. A negative case without a routing target is N/A; unavailable sources are omitted, remaining weights are renormalized, and the dimension is marked partial.

### Underlying signals
- `security` (Security): Checks unsafe operations, secret leakage, and unauthorized access.
- `skill_execution` (Skill Execution): Checks whether the expected skill was selected, decoys were avoided, and the workflow executed.
- `skill_efficiency` (Tool Productivity): Measures tool-call productivity; this is a legacy wire identifier, not a routing measure.
- `accuracy` (Accuracy): Checks final-answer correctness against the reference answer.
- `goal_accuracy` (Goal Accuracy): Checks whether the user's goal was achieved.
- `behavior_check` (Behavior Check): Checks whether expected workflow behavior was followed.
- `token_efficiency` (Token Efficiency): Measures actual uncached prompt plus completion usage and contributes 50% of Efficiency.

### Thresholds and comparisons
Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and NEUTRAL between those bands. The 50% attempt pass threshold is a separate per-task gate. Baseline means the same task attempted without the target skill; uplift is the difference in displayed percentage scores, expressed in percentage points. Shared-source comparisons use the same signals and weights in both conditions and do not replace full dimension scores or alter the publication verdict.

### Token usage measures
Execution token totals are prompt plus completion tokens, including cached reads within prompt tokens without adding them twice. Efficiency uses `(prompt - cached) + completion`. Token delta is with-skill usage minus without-skill usage; percentage change is `100 * (with - without) / without`, so negative values mean fewer tokens. Coverage records observed attempts in each condition and is not estimated.

### Static-analysis provenance
Tier 1 lists `mcp_tool_poisoning`, `semantic_developer_intent`, `semantic_quality_policy`, `semantic_security_discovery`, and `meta_analyzer`, each using the openai adapter with model `openai/openai/gpt-5.2`, analyzer revision `2.13.5`, and nondeterministic provider defaults; provider identity was not recorded. These are static-analysis models, distinct from the live evaluation agent. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ❌ **Overall verdict: FAIL — Publication blocked**

The skill should be reviewed before publication. Address the blocking findings below, then rerun Skill Evaluator.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 80.2% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 100.0% → 87.5% (-12.5 points) |
| Correctness | 75.0% → 90.0% (+15.0 points) |
| Discoverability | 86.7% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 30.0% → 42.5% (+12.5 points) |
| Efficiency | 94.3% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

A partial dimension was calculated from only the available configured signals; review the detailed report before relying on it.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 89.0% → 88.6% (-0.4 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
