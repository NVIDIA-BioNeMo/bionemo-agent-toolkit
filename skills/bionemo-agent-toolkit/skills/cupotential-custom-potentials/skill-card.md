## Description: <br>
Use for focused Python examples of custom pair potentials in cuPotential and OpenMM projects. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 <br>
## Use Case: <br>
Developers and scientific engineers use this skill to construct and validate custom cuPotential pair forces, including WCA and Lennard-Jones-plus-Gaussian interactions, or assess whether a supplied API contract supports a required observable or estimator. <br>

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
- [Expression construction and numerical checks](references/potentials.md) <br>
- [Skill Benchmark: cupotential-custom-potentials](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Analysis, Code, Files, Numerical validation results] <br>
**Output Format:** [Observable-by-observable review table for contract assessments; runnable Python code, raw results, commands, check statuses and a concise conclusion for execution tasks.] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Reports unexecuted tests as NOT_RUN and applicable execution checks as passed, failed or blocked. Separates CPU reference results from native cuPotential execution, preserves failed checks and earlier outputs, and uses a new run subdirectory when the destination already contains results.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
3 evaluation tasks (3 positive) <br>

## Evaluation Metrics Used: <br>
### Measured dimensions

| Dimension | Definition and scoring |
|---|---|
| Security | Whether the skill is safe to use; scored entirely from `security`. |
| Correctness | Whether the answer is correct; scored entirely from `accuracy`. |
| Discoverability | Whether the right skill was loaded when needed; scored entirely from `skill_execution`. Discoverability is not applicable to a no-skill baseline because there is no installed skill to discover. |
| Effectiveness | Whether the skill helped complete the task; the equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%). |
| Efficiency | Whether the workflow avoided wasted tool calls and token usage; `skill_efficiency` (50%) plus `token_efficiency` (50%). Positive-case routing is scored under Discoverability, not Efficiency. N/A sources are omitted, remaining weights are renormalized, and the dimension is marked partial. Only Token Efficiency is comparable in the reported baseline comparison; the full Efficiency scores use different evaluator sources. |

### Underlying signals

- `security`: checks unsafe operations, secret leakage and unauthorized access.
- `accuracy`: checks final-answer correctness against the reference answer.
- `skill_execution`: checks whether the expected skill was selected, decoys were avoided and the workflow executed.
- `goal_accuracy`: checks whether the user's goal was achieved.
- `behavior_check`: checks whether the expected workflow behavior was followed.
- `skill_efficiency`: measures tool-call productivity; this is the legacy wire identifier, not a routing measure.
- `token_efficiency`: measures actual uncached prompt plus completion usage, calculated as `(prompt - cached) + completion`; contributes 50% of Efficiency.

### Thresholds and usage measures

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. The Overall verdict is PASS only when every configured dimension passes for at least one supported agent. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and otherwise NEUTRAL; lift is diagnostic and does not override the verdict gate. The separate per-task attempt pass threshold is 50%.

Baseline means the same task attempted without the target skill. Uplift is the difference between displayed scores in percentage points. Token Usage reports actual execution usage for each observed agent/case pair and both conditions. Total tokens are `prompt + completion`; prompt includes cached reads, so cached tokens are not added twice. Delta is with-skill usage minus without-skill usage; Change is `100 * (with - without) / without`, with negative values indicating fewer tokens. Coverage records observed cases rather than estimated coverage. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ✅ **Overall verdict: PASS — Recommended for publication**

**Publication Recommendation**

Recommended for publication based on the completed evaluation evidence in this report.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 90.6% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 66.7% → 100.0% (+33.3 points) |
| Correctness | 100.0% → 100.0% (±0.0 points) |
| Discoverability | 83.3% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 83.3% → 100.0% (+16.7 points) |
| Efficiency | 69.7% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 73.7% → 78.2% (+4.5 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
0.1.0 (source: SKILL.md frontmatter metadata.version) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
