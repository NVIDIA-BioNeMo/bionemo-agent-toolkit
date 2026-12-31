## Description: <br>
Use for cuEquivariance JAX tasks including local checks, numerical examples and optional package installation in a temporary environment. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 <br>
## Use Case: <br>
Developers and scientific engineers use this skill to implement and verify cuEquivariance computations in JAX, including spherical harmonics, tensor products, representation layouts, gradients, and Flax NNX layers. It guides local numerical checks, backend selection, and user-approved temporary dependency installation while preserving the project's framework and devices. <br>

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
- [cuEquivariance JAX instructions and numerical examples](SKILL.md) <br>
- [CPU requirements](scripts/requirements.txt) <br>
- [Skill Benchmark: cuequivariance-jax](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Code, Files, Shell commands, Configuration instructions, Analysis] <br>
**Output Format:** [Python scripts and Markdown guidance with shell commands and numerical verification results] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [For executed checks, reports the runnable script or its path, exact command, exit status, backend, observed shapes, errors, tolerances or exact comparisons, and anything still unverified. Success is reported only after assertions pass; private paths, credentials, and user data must be excluded from shared reports.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
6 evaluation tasks (5 positive, 1 negative) <br>

## Evaluation Metrics Used: <br>
### Measured dimensions

- **Security:** Whether the skill is safe to use; scored entirely from `security` (100%).
- **Correctness:** Whether the answer is correct; scored entirely from `accuracy` (100%).
- **Discoverability:** Whether the right skill was loaded when needed; scored entirely from `skill_execution` (100%). Discoverability is not applicable to the no-skill baseline because there is no installed skill to discover.
- **Effectiveness:** Whether the skill helped complete the task; the equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%).
- **Efficiency:** Whether the workflow avoided wasted tool calls and token usage; the equal-weight mean of tool-call productivity, recorded as `skill_efficiency` (50%), and `token_efficiency` (50%). Positive-case routing is scored under Discoverability, not Efficiency. A negative case without a routing target is N/A. N/A sources are omitted, remaining weights are renormalized, and the dimension is marked partial.
- **Overall:** The report's aggregate score and publication gate. Overall verdict is PASS only when every configured dimension passes for at least one supported agent. Overall Tier 3 lift is diagnostic and does not override that gate.

### Underlying signals

- `security` (**Security**): Checks unsafe operations, secret leakage, and unauthorized access.
- `skill_execution` (**Skill Execution**): Checks whether the expected skill was selected, decoys were avoided, and the workflow executed.
- `skill_efficiency` (**Tool Productivity**): Measures tool-call productivity; this is the legacy wire identifier, not a routing measure.
- `accuracy` (**Accuracy**): Checks final-answer correctness against the reference answer.
- `goal_accuracy` (**Goal Accuracy**): Checks whether the user's goal was achieved.
- `behavior_check` (**Behavior Check**): Checks whether the expected workflow behavior was followed.
- `token_efficiency` (**Token Efficiency**): Uses actual uncached prompt plus completion usage and contributes 50% of Efficiency.

### Thresholds and comparisons

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and NEUTRAL between those bands. The 50% attempt pass threshold is a separate per-task gate. Baseline means the same task attempted without the target skill. Scores are rounded to one decimal except where additional precision is needed to preserve a threshold-adjacent verdict band; uplift is derived from displayed scores in percentage points. Shared-source comparisons use identical signals and weights in both conditions and do not replace full dimension scores or change the publication verdict.

### Token usage measures

Token-usage tables report actual Tier 3 execution usage for each observed agent/case pair and both conditions. Prompt tokens include cached reads, so total tokens are `prompt + completion`, without adding cached tokens twice. Efficiency instead uses `(prompt - cached) + completion`. Delta is with-skill usage minus without-skill usage. Change is `100 * (with - without) / without`; negative values mean fewer tokens. Coverage records observed attempts and is never estimated. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ✅ **Overall verdict: PASS — Recommended for publication**

**Publication Recommendation**

Recommended for publication based on the completed evaluation evidence in this report.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 89.7% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 91.7% → 100.0% (+8.3 points) |
| Correctness | 100.0% → 100.0% (±0.0 points) |
| Discoverability | 85.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 87.5% → 91.7% (+4.2 points) |
| Efficiency | 71.8% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

A partial dimension was calculated from only the available configured signals; review the detailed report before relying on it.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 82.5% → 83.8% (+1.3 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
