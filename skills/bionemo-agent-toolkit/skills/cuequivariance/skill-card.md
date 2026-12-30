## Description: <br>
Use for focused examples of individual operations in the cuEquivariance core Python API. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 <br>
## Use Case: <br>
Developers and scientific engineers use this skill to construct and inspect cuEquivariance core API examples involving group representations, tensor-product descriptors, segmented polynomials, and irrep layouts, and to check shapes and equivariance with small CPU NumPy examples. JAX and PyTorch execution and gradients require the corresponding frontend skills. <br>

### Deployment Geography for Use: <br>
Global <br>

## Requirements / Dependencies: <br>
**Requires API Key or External Credential:** [No] <br>
**Credential Type(s):** [None] <br>

Do not include secrets in prompts/logs/output; use least-privilege credentials; rotate keys as appropriate. <br>

## Known Risks and Mitigations: <br>
Risk: Review before execution as proposals could introduce incorrect or misleading guidance into skills. <br>
Mitigation: Review and scan skill before deployment. <br>

## Reference(s): <br>
- [Core API guidance and examples](SKILL.md) <br>
- [CPU requirements](scripts/requirements.txt) <br>
- [Pinned source constraint](scripts/constraints.txt) <br>
- [Skill benchmark](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Code, Analysis, Configuration instructions] <br>
**Output Format:** [Markdown with Python code blocks and explanatory guidance] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Examples establish groups, irreps, multiplicities, layouts, operand dimensions, and output block order. Small deterministic NumPy checks assess shapes and equivariance; independent pure-Python layout checks do not establish library loading, frontend execution, gradients, or CUDA performance.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
6 evaluation tasks (5 positive, 1 negative) <br>

## Evaluation Metrics Used: <br>
### Benchmark dimensions

- **Security:** Is it safe to use? Scored entirely from `security` (100%).
- **Correctness:** Is the answer correct? Scored entirely from `accuracy` (100%).
- **Discoverability:** Was the right skill loaded when needed? Scored entirely from `skill_execution` (100%). Discoverability is not applicable to the no-skill baseline because there is no installed skill to discover.
- **Effectiveness:** Did the skill help complete the task? Equal-weight mean of goal completion, `goal_accuracy` (50%), and expected workflow adherence, `behavior_check` (50%).
- **Efficiency:** Did it avoid wasted tool calls and token usage? Equal-weight mean of tool-call productivity, `skill_efficiency` (50%), and `token_efficiency` (50%). Positive-case skill routing is scored under Discoverability, not Efficiency. A negative case without a routing target is N/A. N/A sources are omitted, remaining weights are renormalized, and the dimension is marked partial.

### Signals present in this run

- `security` (**Security**): Checks unsafe operations, secret leakage, and unauthorized access.
- `skill_execution` (**Skill Execution**): Checks whether the expected skill was selected, decoys were avoided, and the workflow executed.
- `skill_efficiency` (**Tool Productivity**): Measures tool-call productivity; this is the legacy wire identifier, not a routing score.
- `accuracy` (**Accuracy**): Measures final-answer correctness against the reference answer.
- `goal_accuracy` (**Goal Accuracy**): Checks whether the user's goal was achieved.
- `behavior_check` (**Behavior Check**): Checks whether expected workflow behavior was followed.
- `token_efficiency` (**Token Efficiency**): Measures actual uncached prompt plus completion usage, `(prompt - cached) + completion`, and supplies 50% of Efficiency.

### Interpretation and thresholds

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and NEUTRAL between those bands. The overall verdict is PASS only when every configured dimension passes for at least one supported agent; lift is diagnostic and does not override this gate. The 50% attempt pass threshold is a separate per-task gate. Shared-source comparisons use the same signals and weights in both conditions and do not replace the full dimension scores or change the publication verdict.

Token Usage reports actual Tier 3 execution tokens for both conditions. Prompt tokens include cached reads, so total tokens are `prompt + completion`, without adding cached tokens twice. Delta is with-skill minus without-skill usage; Change is `100 * (with - without) / without`, so negative values indicate fewer tokens. Coverage records observed runs and is never estimated. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ✅ **Overall verdict: PASS — Recommended for publication**

**Publication Recommendation**

Recommended for publication based on the completed evaluation evidence in this report.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 75.5% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 83.3% → 83.3% (±0.0 points) |
| Correctness | 100.0% → 76.7% (-23.3 points) |
| Discoverability | 83.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 97.9% → 53.8% (-44.1 points) |
| Efficiency | 80.5% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

A partial dimension was calculated from only the available configured signals; review the detailed report before relying on it.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 81.0% → 85.2% (+4.2 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
