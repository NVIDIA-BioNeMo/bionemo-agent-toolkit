## Description: <br>
Drug discovery pipeline reference explaining handoffs between GenMol, DiffDock and Boltz2, with each example sending requests to a single BioNeMo NIM and processing its responses. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 AND CC-BY-4.0 <br>
## Use Case: <br>
Developers and scientific agents use this guide to plan multi-service drug discovery workflows for de novo hit discovery, lead optimization and virtual screening. It explains molecule generation, docking and affinity-prediction handoffs; live execution requires separately approved services, inputs, destinations and budgets. <br>

### Deployment Geography for Use: <br>
Global <br>

## Requirements / Dependencies: <br>
**Requires API Key or External Credential:** [Optional] <br>
**Credential Type(s):** [API key] <br>

Do not include secrets in prompts/logs/output; use least-privilege credentials; rotate keys as appropriate. <br>

## Known Risks and Mitigations: <br>
Risk: Review before execution as proposals could introduce incorrect or misleading guidance into skills. <br>
Mitigation: Review and scan skill before deployment. <br>

## Reference(s): <br>
- [Drug Discovery Pipeline skill definition](SKILL.md) <br>
- [Drug Discovery Pipeline benchmark](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Analysis, Code, Configuration instructions, Files] <br>
**Output Format:** [Markdown guidance with Python examples and JSON request payloads; separately authorized execution produces ranked molecular results and summary counts.] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Defaults to planning without service calls or credential reads. Examples share variables but provide no automatic orchestration, consent checks or recovery, and do not save files. Requested file output requires a separate private-destination check and must not overwrite existing files. Preserve user-specified generation counts and docking and affinity caps; report requested, returned, valid, unique, docked and affinity-scored counts separately.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
1 evaluation tasks (1 positive) <br>

## Evaluation Metrics Used: <br>
### Reported benchmark dimensions

- **Security:** Is it safe to use? Scored entirely from `security`.
- **Correctness:** Is the answer correct? Scored entirely from `accuracy`.
- **Discoverability:** Was the right skill loaded when needed? Scored entirely from `skill_execution`; not applicable to the no-skill baseline because there is no installed skill to discover.
- **Effectiveness:** Did the skill help complete the task? Equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%).
- **Efficiency:** Did it avoid wasted tool calls and token usage? Equal-weight mean of tool-call productivity, recorded as `skill_efficiency` (50%), and `token_efficiency` (50%). Positive-case routing belongs to Discoverability, not Efficiency. N/A sources are omitted, remaining weights are renormalized, and the dimension is marked partial.
- **Overall:** The benchmark reports an Overall score and gates the verdict on every configured dimension passing for at least one supported agent. Lift is diagnostic and does not override this gate.

### Underlying evaluation signals

- `security`: Unsafe operations, secret leakage and unauthorized access.
- `skill_execution` (Skill Execution): Whether the expected skill was selected, decoys were avoided and the workflow executed.
- `skill_efficiency` (Tool Productivity): Tool-call productivity; this legacy wire identifier does not represent routing quality.
- `accuracy` (Accuracy): Final-answer correctness against the reference answer.
- `goal_accuracy` (Goal Accuracy): Whether the user's goal was achieved.
- `behavior_check` (Behavior Check): Whether expected workflow behavior was followed.
- `token_efficiency` (Token Efficiency): Actual uncached prompt plus completion usage, contributing 50% of Efficiency.

### Thresholds and comparisons

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and NEUTRAL between those bands. The 50% attempt pass threshold is a separate per-task gate. Baseline means the same task attempted without the target skill; uplift is expressed in percentage points from displayed scores. Shared-source comparisons use identical signals and weights in both conditions and do not replace full dimension scores or change the publication verdict.

### Token usage

Execution usage is reported for every observed agent/case pair in both conditions. Total tokens are prompt plus completion, with cached reads already included in prompt tokens. Efficiency uses `(prompt - cached) + completion`. Delta is with-skill minus without-skill usage; percentage change is `100 * (with - without) / without`, with negative values indicating fewer tokens. Coverage records observed cases and is never estimated. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ❌ **Overall verdict: FAIL — Publication blocked**

The skill should be reviewed before publication. Address the blocking findings below, then rerun Skill Evaluator.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 61.7% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 50.0% → 50.0% (±0.0 points) |
| Correctness | 60.0% → 80.0% (+20.0 points) |
| Discoverability | 80.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 7.1% → 42.9% (+35.8 points) |
| Efficiency | 55.4% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 79.0% → 77.5% (-1.5 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
