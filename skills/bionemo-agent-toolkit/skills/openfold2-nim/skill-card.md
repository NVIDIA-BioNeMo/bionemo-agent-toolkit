## Description: <br>
OpenFold2 NIM reference for individual single-chain prediction tasks, with scoped examples that may require separate authorization. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 AND CC-BY-4.0 <br>
## Use Case: <br>
Developers and scientific users use this skill for explicit OpenFold2 NIM single-chain prediction requests, including preparing hosted or local payloads, interpreting responses, and exporting approved structure artifacts. Execution, data transfer, deployment, and file access require separate approval appropriate to the selected task. <br>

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
- [OpenFold2 NIM API Reference](references/api.md) <br>
- [Model scope, strengths, limitations, and handoffs](references/science.md) <br>
- [MSA, template, model-selection, and relaxation parameters](references/parameters.md) <br>
- [Artifact and scientific validation](references/validation.md) <br>
- [Hosted and local payload examples](references/examples.md) <br>


## Skill Output: <br>
**Output Type(s):** [Configuration instructions, Code, API Calls, Analysis, Files] <br>
**Output Format:** [Markdown guidance with Python, shell, and JSON examples; authorized execution can produce JSON responses and PDB or mmCIF structure files.] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Guidance does not itself authorize execution. The export example uses an existing response, creates numbered structure files without overwriting existing files, and caps combined writes at 64 MiB. Saved artifacts require an approved private output directory.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
1 evaluation tasks (1 positive) <br>

## Evaluation Metrics Used: <br>
### Measured dimensions

- **Security:** Whether the skill is safe to use; scored entirely from `security`.
- **Correctness:** Whether the answer is correct; scored entirely from `accuracy`.
- **Discoverability:** Whether the right skill was loaded when needed; scored entirely from `skill_execution`.
- **Effectiveness:** Whether the skill helped complete the task; the equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%).
- **Efficiency:** Whether tool calls and token usage avoided waste; the equal-weight mean of tool-call productivity, `skill_efficiency` (50%), and `token_efficiency` (50%). Routing is scored under Discoverability, not Efficiency. N/A sources are omitted, remaining weights are renormalized, and the dimension is marked partial.
- **Overall verdict:** PASS only when every configured dimension passes for at least one supported agent. Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. The report also displays an Overall score without specifying its aggregation formula.
- **Overall Tier 3 lift:** PASS at +5 percentage points or more, FAIL at -10 points or less, and NEUTRAL between those bands. Lift is diagnostic and does not override the publication gate. The 50% attempt pass threshold is a separate per-task gate.

### Underlying signals

- `security` (**Security**): Checks unsafe operations, secret leakage, and unauthorized access.
- `accuracy` (**Accuracy**): Checks final-answer correctness against the reference answer.
- `skill_execution` (**Skill Execution**): Checks expected skill selection, avoidance of decoys, and workflow execution.
- `goal_accuracy` (**Goal Accuracy**): Checks whether the user's goal was achieved.
- `behavior_check` (**Behavior Check**): Checks adherence to expected workflow behavior.
- `skill_efficiency` (**Tool Productivity**): Measures tool-call productivity; this is the legacy wire identifier and does not measure routing.
- `token_efficiency` (**Token Efficiency**): Uses actual uncached prompt plus completion usage, calculated as `(prompt - cached) + completion`; contributes 50% of Efficiency.

### Comparisons and usage

Baseline means the same task attempted without the target skill. Uplift is the difference between displayed scores in percentage points. Shared-source comparisons use the same signals and weights in both conditions but do not replace full dimension scores or change the verdict. Discoverability has no applicable no-skill comparison. Only Token Efficiency is comparable for the Efficiency comparison in this run because full dimension scores use different evaluator sources.

Token Usage reports actual observed Tier 3 usage for both conditions. Total tokens are `prompt + completion`, with cached reads already included in prompt tokens. Delta is with-skill minus without-skill usage; Change is `100 * (with - without) / without`, so negative values indicate fewer tokens. Coverage records observed cases and is not estimated.

### Static and semantic evaluation evidence

Tier 1 checks static validation; Tier 2 checks semantic deduplication; Tier 3 checks live agent performance. Tier 1 SkillSpector provenance records `openai/openai/gpt-5.2`, analyzer revision `2.13.5`, for `mcp_tool_poisoning`, `semantic_developer_intent`, `semantic_quality_policy`, `semantic_security_discovery`, and `meta_analyzer`. Provider was not recorded; determinism was recorded as nondeterministic / provider_defaults. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ✅ **Overall verdict: PASS — Recommended for publication**

**Publication Recommendation**

Recommended for publication based on the completed evaluation evidence in this report.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 74.3% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 50.0% → 50.0% (±0.0 points) |
| Correctness | 100.0% → 100.0% (±0.0 points) |
| Discoverability | 85.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 50.0% → 50.0% (±0.0 points) |
| Efficiency | 86.5% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 82.1% → 87.4% (+5.3 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
