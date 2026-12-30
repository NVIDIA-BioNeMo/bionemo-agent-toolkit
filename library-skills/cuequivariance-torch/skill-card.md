## Description: <br>
Provides individual examples of working with cuEquivariance in PyTorch, with approval required for local runs and package installation. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 <br>
## Use Case: <br>
Developers and scientific engineers use this skill to write, run, and check cuEquivariance PyTorch examples involving equivariant layers, tensor products, graph operations, layout conversion, and autograd. It supports CPU reference checks and guidance on compatible CUDA backends while preserving the project's environment. <br>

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
- [CPU environment guide](references/cpu-environment.md) <br>
- [Package requirements](scripts/requirements.txt) <br>
- [Hashed CPU wheels](scripts/torch-cpu-wheels.txt) <br>
- [Skill benchmark](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Code, Files, Shell commands, Configuration instructions, Analysis] <br>
**Output Format:** [Markdown with Python and shell code blocks, runnable Python scripts, and execution reports] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [For execution requests, provide the script or saved path, command, interpreter, package versions, device, dtype, backend, and final exit status; report observed shapes, numerical errors, tolerances, and requested gradient checks. Distinguish passed, failed, and unrun checks, preserve requested artifacts, and obtain separate approval for installations, downloads, overwrites, or changes outside the authorized execution scope.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
6 evaluation tasks (5 positive, 1 negative) <br>

## Evaluation Metrics Used: <br>
### Reported benchmark dimensions

- **Security:** Whether the skill is safe to use; scored entirely from `security`.
- **Correctness:** Whether the final answer is correct; scored entirely from `accuracy`.
- **Discoverability:** Whether the right skill was loaded when needed; scored entirely from `skill_execution`. This dimension is not applicable to the no-skill baseline because there is no installed skill to discover.
- **Effectiveness:** Whether the skill helped complete the task; the equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%).
- **Efficiency:** Whether the skill avoided wasted tool calls and token usage; `skill_efficiency` (50%) plus `token_efficiency` (50%). Positive-case routing is scored under Discoverability, not Efficiency. A negative case without a routing target is N/A; unavailable sources are omitted, remaining weights are renormalized, and the dimension is marked partial.
- **Overall:** The benchmark reports an overall score and gates its overall verdict on every configured dimension passing for at least one supported agent. The report does not specify an overall-score aggregation formula.

### Underlying evaluation signals

- `security` (**Security**): Checks unsafe operations, secret leakage, and unauthorized access.
- `skill_execution` (**Skill Execution**): Checks whether the expected skill was selected, decoys were avoided, and the workflow executed.
- `skill_efficiency` (**Tool Productivity**): Measures tool-call productivity; this is the legacy wire identifier, not a routing measure.
- `accuracy` (**Accuracy**): Checks final-answer correctness against the reference answer.
- `goal_accuracy` (**Goal Accuracy**): Checks whether the user's goal was achieved.
- `behavior_check` (**Behavior Check**): Checks whether the expected workflow behavior was followed.
- `token_efficiency` (**Token Efficiency**): Uses actual uncached prompt plus completion usage and contributes 50% of Efficiency.

### Scoring and comparison definitions

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more and FAIL at -10 points or less; intermediate values are NEUTRAL. Lift is diagnostic and does not override the overall dimension gate. The 50% per-task attempt pass threshold is a separate gate.

Baseline means the same task attempted without the target skill. Uplift is the difference between displayed scores in percentage points. Shared-source comparisons use the same signals and weights for both conditions; only Token Efficiency is comparable in the Efficiency comparison.

Token Usage reports prompt plus completion tokens, including cached reads within prompt tokens without adding them twice. Efficiency instead uses `(prompt - cached) + completion`. Token delta is with-skill usage minus without-skill usage; percentage change is `100 * (with - without) / without`, so a negative change means fewer tokens. Coverage reports observed attempts and is not estimated. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ✅ **Overall verdict: PASS — Recommended for publication**

**Publication Recommendation**

Recommended for publication based on the completed evaluation evidence in this report.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 92.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 100.0% → 100.0% (±0.0 points) |
| Correctness | 100.0% → 100.0% (±0.0 points) |
| Discoverability | 87.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 97.9% → 100.0% (+2.1 points) |
| Efficiency | 73.2% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

A partial dimension was calculated from only the available configured signals; review the detailed report before relying on it.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 83.3% → 86.8% (+3.5 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
