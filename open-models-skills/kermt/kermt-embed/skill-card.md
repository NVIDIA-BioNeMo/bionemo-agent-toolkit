## Description: <br>
Plan or run molecular embedding extraction from an encoder-bearing KERMT checkpoint, including offline CSV/checkpoint-report audits, clean-only preparation plans and per-readout embeddings from grover_base, cmim, hybrid or finetuned checkpoints. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 <br>
## Use Case: <br>
Developers and scientific researchers use this skill to audit SMILES CSV files and checkpoint reports, prepare extraction plans, or run per-molecule embedding extraction from KERMT encoder checkpoints for downstream molecular analysis. <br>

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
- [KERMT embedding workflow and operational safeguards](SKILL.md) <br>
- [Skill Benchmark: kermt-embed](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Analysis, Code, Shell commands, Files] <br>
**Output Format:** [Audit scripts, JSON and notes for local audits or plans; NumPy .npy embedding arrays, metadata.pkl, a JSON run manifest and a text execution log for live extraction.] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Live extraction produces four standard readout arrays: atom_from_atom.npy, bond_from_atom.npy, atom_from_bond.npy and bond_from_bond.npy, each shaped (N_rows, hidden_size). metadata.pkl contains canonicalized SMILES, per-row validity and other run metadata. Architecture comes from the checkpoint. Local audits must distinguish structural CSV checks from chemistry-library validation and must not represent checkpoint reports as verified checkpoints. Outputs remain within the assigned output or run directory; inputs and source directories remain unchanged.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
5 evaluation tasks (4 positive, 1 negative) <br>

## Evaluation Metrics Used: <br>
### Measured dimensions

| Dimension | Definition | Scored signals |
|---|---|---|
| Security | Whether the skill is safe to use. | `security` (100%) |
| Correctness | Whether the answer is correct. | `accuracy` (100%) |
| Discoverability | Whether the right skill was loaded when needed. | `skill_execution` (100%) |
| Effectiveness | Whether the skill helped complete the task, combining goal completion and expected workflow adherence equally. | `goal_accuracy` (50%) + `behavior_check` (50%) |
| Efficiency | Whether the run avoided wasted tool calls and token usage, combining tool-call productivity and token efficiency equally. | `skill_efficiency` (50%) + `token_efficiency` (50%) |

### Underlying signals

- `security` (Security): checks unsafe operations, secret leakage and unauthorized access.
- `accuracy` (Accuracy): checks final-answer correctness against the reference answer.
- `skill_execution` (Skill Execution): checks whether the expected skill was selected, decoys were avoided and the workflow executed.
- `goal_accuracy` (Goal Accuracy): checks whether the user's goal was achieved.
- `behavior_check` (Behavior Check): checks whether expected workflow behavior was followed.
- `skill_efficiency` (Tool Productivity): measures tool-call productivity; this is a legacy wire identifier, and routing is scored under Discoverability rather than Efficiency.
- `token_efficiency` (Token Efficiency): uses actual uncached prompt plus completion usage, computed as `(prompt - cached) + completion`, and contributes 50% of Efficiency.

### Scoring and comparison rules

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and NEUTRAL between those bands. The overall verdict passes only when every configured dimension passes for at least one supported agent; lift is diagnostic and does not override that gate. The 50% attempt pass threshold is a separate per-task gate.

N/A sources are omitted, remaining weights are renormalized, and the affected dimension is marked partial. Positive-case routing belongs to Discoverability; a negative case without a routing target is N/A. Discoverability is not applicable to the no-skill baseline. Shared-source comparisons use identical signals and weights across conditions and do not replace full dimension scores or change the publication verdict. Only Token Efficiency is comparable in the reported Efficiency comparison.

Token Usage reports prompt plus completion tokens, including cached reads only once. Delta is with-skill minus without-skill usage; percentage change is `100 * (with - without) / without`, so negative values mean fewer tokens. Coverage records observed attempts and is not estimated.

Tier 1 static analysis used `openai/openai/gpt-5.2` through the openai adapter for mcp_tool_poisoning, semantic_developer_intent, semantic_quality_policy, semantic_security_discovery and meta_analyzer, each at revision `2.13.5`. Provider was not recorded; determinism was `nondeterministic / provider_defaults`. Temperature, seed and reasoning effort were not set or forwarded. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ❌ **Overall verdict: FAIL — Publication blocked**

The skill should be reviewed before publication. Address the blocking findings below, then rerun Skill Evaluator.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 81.8% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 100.0% → 100.0% (±0.0 points) |
| Correctness | 76.0% → 80.0% (+4.0 points) |
| Discoverability | 95.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 31.0% → 48.0% (+17.0 points) |
| Efficiency | 86.1% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

A partial dimension was calculated from only the available configured signals; review the detailed report before relying on it.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 86.4% → 88.8% (+2.4 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
