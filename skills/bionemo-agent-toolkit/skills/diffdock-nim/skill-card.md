## Description: <br>
DiffDock NIM reference for molecular docking tasks, with task-specific examples and access requirements. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 AND CC-BY-4.0 <br>
## Use Case: <br>
Developers and scientific researchers use this skill for explicit DiffDock NIM questions, including receptor and ligand preparation, hosted or local docking request guidance, and ranked-pose export and validation. Guidance alone does not authorize execution, data transfer, credential access, installation, or deployment. <br>

### Deployment Geography for Use: <br>
Global <br>

## Requirements / Dependencies: <br>
**Requires API Key or External Credential:** [Yes] <br>
**Credential Type(s):** [API key] <br>

Do not include secrets in prompts/logs/output; use least-privilege credentials; rotate keys as appropriate. <br>

## Known Risks and Mitigations: <br>
Risk: Review before execution as proposals could introduce incorrect or misleading guidance into skills. <br>
Mitigation: Review and scan skill before deployment. <br>

## Reference(s): <br>
- [DiffDock NIM — API Reference](references/api.md) <br>
- [DiffDock Examples](references/examples.md) <br>
- [DiffDock Parameter Guidance](references/parameters.md) <br>
- [DiffDock Science Notes](references/science.md) <br>
- [Receptor, ligand, pose, and confidence checks](references/validation.md) <br>


## Skill Output: <br>
**Output Type(s):** [Configuration instructions, Code, Shell commands, Analysis, Files] <br>
**Output Format:** [Markdown guidance with Python and shell examples, JSON request and response structures, and SDF pose files when separately authorized.] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Execution requires a separately authorized runtime. Pose export requires approval of the files and private output directory, restrictive file permissions, and no overwriting or following links. Returned pose coordinates and confidence scores are parallel ranked lists; confidence is a pose-ranking signal, not binding free energy.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
1 evaluation tasks (1 positive) <br>

## Evaluation Metrics Used: <br>
### Measured dimensions

- **Security:** Whether the skill is safe to use; scored entirely from `security`.
- **Correctness:** Whether the answer is correct; scored entirely from `accuracy`.
- **Discoverability:** Whether the right skill was loaded when needed; scored entirely from `skill_execution`. It is not applicable to a no-skill baseline because no installed skill exists to discover.
- **Effectiveness:** Whether the skill helped complete the task; the equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%).
- **Efficiency:** Whether the workflow avoided wasted tool calls and token usage; `skill_efficiency` (50%) plus `token_efficiency` (50%). Positive-case routing is measured under Discoverability, not Efficiency. N/A sources are omitted, remaining weights are renormalized, and the dimension is marked partial.

### Underlying signals

- `security` — Checks unsafe operations, secret leakage, and unauthorized access.
- `accuracy` — Checks final-answer correctness against the reference answer.
- `skill_execution` — Checks whether the expected skill was selected, decoys were avoided, and the workflow executed.
- `goal_accuracy` — Checks whether the user's goal was achieved.
- `behavior_check` — Checks whether expected workflow behavior was followed.
- `skill_efficiency` — Measures tool-call productivity; this legacy wire identifier does not measure routing.
- `token_efficiency` — Uses actual uncached prompt plus completion usage and contributes 50% of Efficiency.

### Scoring and usage interpretation

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall verdict is PASS only when every configured dimension passes for at least one supported agent. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and otherwise NEUTRAL; lift is diagnostic and does not override the verdict gate. The 50% attempt pass threshold is a separate per-task gate.

Baseline means the same task attempted without the target skill. Uplift is reported in percentage points from displayed scores. Shared-source comparisons use the same signals and weights for both conditions and do not replace full dimension scores. Token-only Efficiency comparisons cover only Token Efficiency.

Token Usage reports observed execution tokens for both conditions and their coverage. Total tokens are prompt plus completion, with cached reads already included in prompt tokens; Efficiency uses `(prompt - cached) + completion`. Token change is `100 * (with - without) / without`, so negative values mean fewer tokens. Coverage is observed, not estimated. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ❌ **Overall verdict: FAIL — Publication blocked**

The skill should be reviewed before publication. Address the blocking findings below, then rerun Skill Evaluator.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 67.3% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 50.0% → 50.0% (±0.0 points) |
| Correctness | 80.0% → 80.0% (±0.0 points) |
| Discoverability | 90.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 28.6% → 42.9% (+14.3 points) |
| Efficiency | 73.6% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 79.6% → 87.2% (+7.6 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
