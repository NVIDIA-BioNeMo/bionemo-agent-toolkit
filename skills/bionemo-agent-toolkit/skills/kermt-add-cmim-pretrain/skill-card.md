## Description: <br>
Convert a grover_base checkpoint (encoder-only or encoder + vocab heads) into a hybrid checkpoint by adding a randomly-initialized cMIM decoder + latent_dist, then continue pretraining on the user's corpus as hybrid (vocab + contrast). <br>

This skill is for research and development only. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 <br>
## Use Case: <br>
Developers and molecular machine-learning researchers use this experimental workflow to extend an existing grover_base pretraining checkpoint with a cMIM decoder and continue hybrid pretraining on their own molecular corpus without restarting from scratch. Downstream performance must be validated on the user's benchmark before relying on the upgraded checkpoint for production work. <br>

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
- [Skill Benchmark: kermt-add-cmim-pretrain](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Files, Analysis] <br>
**Output Format:** [PyTorch checkpoint files, JSON upgrade summaries and run manifests, and a user-facing report with checkpoint, run-manifest, log, and TensorBoard pointers] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Writes a new upgraded.pt without modifying the input checkpoint; rebuilds vocabulary heads for the new corpus; surfaces upgrade warnings and records upgrade-summary provenance in run.json. Replay records are untrusted and must not be executed.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
4 evaluation tasks (3 positive, 1 negative) <br>

## Evaluation Metrics Used: <br>
### Reported benchmark dimensions

- **Security:** Is it safe to use? Scored entirely from `security` (100%).
- **Correctness:** Is the answer correct? Scored entirely from `accuracy` (100%).
- **Discoverability:** Was the right skill loaded when needed? Scored entirely from `skill_execution` (100%). Discoverability is not applicable to the no-skill baseline because no skill is installed to discover.
- **Effectiveness:** Did the skill help complete the task? Equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%).
- **Efficiency:** Did it avoid wasted tool calls and token usage? Equal-weight mean of tool-call productivity, identified by the backward-compatible `skill_efficiency` wire id (50%), and `token_efficiency` (50%). Positive-case routing belongs to Discoverability, not Efficiency; a negative case without a routing target is N/A. N/A sources are omitted, remaining weights are renormalized, and the dimension is marked partial.
- **Overall:** The results table reports an overall score. The overall verdict is PASS only when every configured dimension passes for at least one supported agent. Overall Tier 3 lift is diagnostic and does not override this gate.

### Underlying evaluation signals

- `security` (**Security**): unsafe operations, secret leakage, and unauthorized access.
- `skill_execution` (**Skill Execution**): whether the expected skill was selected, decoys were avoided, and the workflow executed.
- `skill_efficiency` (**Tool Productivity**): tool-call productivity; this legacy wire id does not measure routing, which is scored under Discoverability.
- `accuracy` (**Accuracy**): final-answer correctness against the reference answer.
- `goal_accuracy` (**Goal Accuracy**): whether the user's goal was achieved.
- `behavior_check` (**Behavior Check**): whether the expected workflow behavior was followed.
- `token_efficiency` (**Token Efficiency**): actual uncached prompt plus completion usage, contributing 50% of Efficiency.

### Scoring and usage interpretation

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and NEUTRAL between those bands. The 50% attempt pass threshold is a separate per-task gate. Uplift is measured in percentage points from displayed baseline and skill-assisted scores. Shared-source comparisons use the same signals and weights in both conditions and do not replace full dimension scores or change the publication verdict.

Token Usage reports actual Tier 3 execution usage for each observed agent/case pair and both conditions. Total tokens are prompt plus completion, including cached reads only once. Efficiency uses `(prompt - cached) + completion`. Token delta is with-skill usage minus without-skill usage; percentage change is `100 * (with - without) / without`, with negative values indicating fewer tokens. Coverage records observed attempts and is never estimated.

Tier 1 static validation, Tier 2 semantic deduplication, and Tier 3 live agent evaluation provide the reported tier-status evidence. Tier 1 LLM analyzers used `openai/openai/gpt-5.2`, revision `2.13.5`, with nondeterministic provider-default settings; this is analyzer provenance, distinct from the evaluated Codex agent. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ✅ **Overall verdict: PASS — Recommended for publication**

**Publication Recommendation**

Recommended for publication based on the completed evaluation evidence in this report.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 80.3% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 100.0% → 100.0% (±0.0 points) |
| Correctness | 90.0% → 85.0% (-5.0 points) |
| Discoverability | 90.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 32.5% → 52.5% (+20.0 points) |
| Efficiency | 74.1% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

A partial dimension was calculated from only the available configured signals; review the detailed report before relying on it.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 82.2% → 88.1% (+5.9 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
