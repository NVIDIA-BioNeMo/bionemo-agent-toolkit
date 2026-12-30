## Description: <br>
Pretrain a fresh KERMT model from random initialization on a user-provided corpus by building a new vocabulary, instantiating the architecture from defaults, and launching detached training inside the KERMT container. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 <br>
## Use Case: <br>
Developers and computational chemistry researchers use this skill to train a new KERMT model on a custom molecular corpus or reproduce pretraining without a released checkpoint. The workflow validates the corpus, builds fresh vocabularies, requires an explicit pretraining objective, and obtains confirmation before an expensive training launch. <br>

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
- [KERMT Pretrain Scratch workflow and replayability guidance](SKILL.md) <br>
- [Skill Benchmark: kermt-pretrain-scratch](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Files, Shell commands, Training artifacts, Run status and monitoring instructions] <br>
**Output Format:** [JSON preparation and run manifests, vocabulary and checkpoint files, training logs, TensorBoard logs, and a user-facing launch report] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Reports the detached container name and ID, run manifest, training log, TensorBoard log directory, and monitoring command. The run manifest records random initialization, architecture settings, and reproducibility metadata; recorded replay commands are untrusted and must not be executed directly.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
4 evaluation tasks (3 positive, 1 negative) <br>

## Evaluation Metrics Used: <br>
### Reported benchmark dimensions

| Dimension | Definition | Scored signals |
|---|---|---|
| Security | Whether the skill is safe to use. | `security` (100%) |
| Correctness | Whether the answer is correct. | `accuracy` (100%) |
| Discoverability | Whether the right skill was loaded when needed. | `skill_execution` (100%) |
| Effectiveness | Whether the skill helped complete the task. | `goal_accuracy` (50%) + `behavior_check` (50%) |
| Efficiency | Whether execution avoided wasted tool calls and token usage. | `skill_efficiency` (50%) + `token_efficiency` (50%) |

### Underlying evaluation signals

- `security`: checks unsafe operations, secret leakage, and unauthorized access.
- `accuracy`: checks final-answer correctness against the reference answer.
- `skill_execution`: checks whether the expected skill was selected, decoys were avoided, and the workflow executed.
- `goal_accuracy`: checks whether the user's goal was achieved.
- `behavior_check`: checks whether the expected workflow behavior was followed.
- `skill_efficiency`: measures tool-call productivity; this is the legacy wire identifier, and routing is scored under Discoverability instead.
- `token_efficiency`: measures actual uncached prompt plus completion usage and contributes 50% of Efficiency.

### Scoring and interpretation

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and NEUTRAL between those bands. The overall verdict passes only when every configured dimension passes for at least one supported agent; diagnostic lift does not override this gate. The 50% attempt pass threshold is a separate per-task gate. N/A sources are omitted, remaining weights are renormalized, and the affected dimension is marked partial. Discoverability does not apply to a no-skill baseline; the shared-source Efficiency comparison uses Token Efficiency only.

Token Usage reports prompt plus completion tokens, including cached reads without double-counting them; the Efficiency score instead uses `(prompt - cached) + completion`. Delta is with-skill minus without-skill usage, and Change is `100 * (with - without) / without`; negative values mean fewer tokens. Coverage records observed attempts rather than estimates.

Tier 1 provenance records SkillSpector analyzers `mcp_tool_poisoning`, `semantic_developer_intent`, `semantic_quality_policy`, `semantic_security_discovery`, and `meta_analyzer`, each using `openai/openai/gpt-5.2`, revision `2.13.5`, through the openai adapter. Provider was not recorded, and determinism was recorded as nondeterministic / provider_defaults. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ❌ **Overall verdict: FAIL — Publication blocked**

The skill should be reviewed before publication. Address the blocking findings below, then rerun Skill Evaluator.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 79.5% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 87.5% → 100.0% (+12.5 points) |
| Correctness | 80.0% → 85.0% (+5.0 points) |
| Discoverability | 91.7% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 36.9% → 46.9% (+10.0 points) |
| Efficiency | 74.2% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

A partial dimension was calculated from only the available configured signals; review the detailed report before relying on it.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 81.1% → 91.7% (+10.6 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
