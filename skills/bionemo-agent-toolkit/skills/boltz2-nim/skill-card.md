## Description: <br>
Use only for explicit Boltz2 NIM tasks, with separate examples covering Docker setup, readiness checks, API payloads, approved requests and optional exports. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 AND CC-BY-4.0 <br>
## Use Case: <br>
Developers and scientific users use this skill for explicitly requested Boltz2 NIM payload review, operator-guided local deployment, readiness checks, approved prediction requests, and optional structure exports. Payload review requires no service connection, and permission to submit a request does not authorize saving its response. <br>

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
- [Boltz2 NIM — Full API Reference](references/boltz2-api.md) <br>
- [Boltz2 Examples](references/examples.md) <br>
- [Boltz2 Parameter Guidance](references/parameters.md) <br>
- [Scientific purpose, strengths, limitations, and handoffs](references/science.md) <br>
- [Response and structure validation](references/validation.md) <br>


## Skill Output: <br>
**Output Type(s):** [Analysis, Code, Configuration instructions, Shell commands, API Calls, Files] <br>
**Output Format:** [Markdown guidance with Python, shell, and JSON examples; requested confidence and affinity fields; optional mmCIF (.cif) exports] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Keep prediction results in memory by default and raw responses out of logs. Export only with approval to a private output directory, apply the documented response checks and export safeguards, and list only .cif paths actually written. Docker commands are for the operator; the agent has no shell permission.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
1 evaluation tasks (1 positive) <br>

## Evaluation Metrics Used: <br>
### Dimensions

- **Security:** Is it safe to use? Scored entirely from `security` (100%).
- **Correctness:** Is the answer correct? Scored entirely from `accuracy` (100%).
- **Discoverability:** Was the right skill loaded when needed? Scored entirely from `skill_execution` (100%); not applicable to a no-skill baseline because there is no installed skill to discover.
- **Effectiveness:** Did the skill help complete the task? Equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%).
- **Efficiency:** Did it avoid wasted tool calls and token usage? Equal-weight mean of tool-call productivity, using the backward-compatible `skill_efficiency` identifier (50%), and `token_efficiency` (50%). Positive-case routing is scored under Discoverability, not Efficiency. N/A sources are omitted, remaining weights are renormalized, and the dimension is marked partial.

### Signals present in this run

- `security` (Security): unsafe operations, secret leakage, and unauthorized access.
- `skill_execution` (Skill Execution): whether the expected skill was selected, decoys were avoided, and the workflow executed.
- `skill_efficiency` (Tool Productivity): tool-call productivity; its legacy identifier does not mean routing is included here.
- `accuracy` (Accuracy): final-answer correctness against the reference answer.
- `goal_accuracy` (Goal Accuracy): whether the user's goal was achieved.
- `behavior_check` (Behavior Check): whether the expected workflow behavior was followed.
- `token_efficiency` (Token Efficiency): actual uncached prompt plus completion usage, contributing 50% of Efficiency.

### Scoring and usage definitions

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and NEUTRAL between those bands. The overall verdict is PASS only when every configured dimension passes for at least one supported agent; diagnostic lift does not override this gate. The 50% attempt pass threshold is a separate per-task gate.

Baseline means the same task attempted without the target skill. Scores are rounded to one decimal, with additional precision for threshold-adjacent values; uplift is derived from displayed scores and expressed in percentage points. Shared-source comparisons use identical signals and weights in both conditions and do not replace full dimension scores or change the publication verdict.

Token Usage reports actual Tier 3 execution usage for each observed agent/case pair and both conditions. Total tokens are prompt plus completion, with cached reads already included in prompt tokens. Efficiency uses uncached prompt plus completion: `(prompt - cached) + completion`. Token change is `100 * (with - without) / without`; negative means fewer tokens. Coverage records observed cases rather than estimates.

Tier 1 static validation, Tier 2 semantic deduplication, and Tier 3 live agent evaluation report their status and validator/finding counts. Tier 1 LLM analysis used `openai/openai/gpt-5.2`, analyzer revision `2.13.5`, for mcp_tool_poisoning, semantic_developer_intent, semantic_quality_policy, semantic_security_discovery, and meta_analyzer; provider was not recorded and determinism was nondeterministic / provider_defaults. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ❌ **Overall verdict: FAIL — Publication blocked**

The skill should be reviewed before publication. Address the blocking findings below, then rerun Skill Evaluator.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 65.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 50.0% → 50.0% (±0.0 points) |
| Correctness | 100.0% → 80.0% (-20.0 points) |
| Discoverability | 80.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 35.7% → 42.9% (+7.2 points) |
| Efficiency | 71.9% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 77.1% → 83.8% (+6.7 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
