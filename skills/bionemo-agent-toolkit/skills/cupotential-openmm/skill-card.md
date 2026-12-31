## Description: <br>
Provides OpenMM and cuPotential simulation examples whose individual steps may use CUDA, write a checkpoint or launch a Python subprocess. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 <br>
## Use Case: <br>
Developers and scientific computing engineers use this skill to adapt supplied OpenMM systems to cuPotential while preserving simulation settings, prepare native CUDA execution, and validate checkpoint restoration. A separate stock OpenMM CPU or Reference control tests checkpoint restoration without establishing cuPotential or CUDA correctness. <br>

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
- [Conversion, execution and restart](references/simulation.md) <br>
- [Skill Benchmark: cupotential-openmm](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Code, Shell commands, Analysis, Files] <br>
**Output Format:** [Adapted Python scripts and simulation reports, with JSON reports, XML definitions and state, binary checkpoints, and process logs for executed CPU reference tests] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Reports actual steps, preserved settings, deliberate changes, force inventories, restoration comparisons and unresolved errors. Execution and file creation require explicit approval; private simulation artifacts remain on disk after failure. CPU reference results distinguish cuPotential/CUDA as NOT_RUN, and preparation-only reports identify unexecuted checks.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
3 evaluation tasks (3 positive) <br>

## Evaluation Metrics Used: <br>
### Measured dimensions

- **Security:** Whether the skill is safe to use; scored entirely from `security`.
- **Correctness:** Whether the answer is correct; scored entirely from `accuracy`.
- **Discoverability:** Whether the right skill was loaded when needed; scored entirely from `skill_execution`. This dimension is not applicable to a no-skill baseline.
- **Effectiveness:** Whether the skill helped complete the task; the equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%).
- **Efficiency:** Whether execution avoided wasted tool calls and token usage; `skill_efficiency` (50%) plus `token_efficiency` (50%). Positive-case routing is scored under Discoverability, not Efficiency. N/A sources are omitted, remaining weights are renormalized, and the dimension is marked partial.

### Underlying signals

- `security` (Security): Checks unsafe operations, secret leakage, and unauthorized access.
- `accuracy` (Accuracy): Checks final-answer correctness against the reference answer.
- `skill_execution` (Skill Execution): Checks whether the expected skill was selected, decoys were avoided, and the workflow executed.
- `goal_accuracy` (Goal Accuracy): Checks whether the user's goal was achieved.
- `behavior_check` (Behavior Check): Checks whether expected workflow behavior was followed.
- `skill_efficiency` (Tool Productivity): Measures tool-call productivity; this is a legacy wire identifier, not a routing score.
- `token_efficiency` (Token Efficiency): Uses actual uncached prompt plus completion usage, `(prompt - cached) + completion`, and contributes 50% of Efficiency.

### Additional reported measures and scoring rules

- **Token usage:** Reports actual Tier 3 prompt plus completion tokens, including cached prompt reads once, for every observed agent/case pair and both conditions. Delta is with-skill minus without-skill usage; percentage change is `100 * (with - without) / without`, so negative values mean fewer tokens. Coverage records observed cases and is not estimated.
- **Uplift:** Difference between displayed with-skill and baseline scores in percentage points. Shared-source comparisons use identical signals and weights across conditions and do not replace full dimension scores or change the verdict.
- **Dimension bands:** PASS at 50% or above; NEUTRAL from 40% to below 50%; FAIL below 40%.
- **Overall Tier 3 lift:** PASS at +5 points or more; FAIL at -10 points or less; otherwise NEUTRAL. Lift is diagnostic and does not override the overall verdict gate.
- **Overall verdict:** PASS only when every configured dimension passes for at least one supported agent. The separate per-task attempt pass threshold is 50%. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ✅ **Overall verdict: PASS — Recommended for publication**

**Publication Recommendation**

Recommended for publication based on the completed evaluation evidence in this report.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 85.1% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 33.3% → 83.3% (+50.0 points) |
| Correctness | 100.0% → 100.0% (±0.0 points) |
| Discoverability | 78.3% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 100.0% → 100.0% (±0.0 points) |
| Efficiency | 63.8% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 66.8% → 72.8% (+6.0 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
0.1.0 (source: SKILL.md frontmatter metadata.version) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
