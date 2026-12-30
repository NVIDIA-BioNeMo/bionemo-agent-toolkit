## Description: <br>
Review explicitly requested CodonFM scoring or source-audit operations for compatibility with supplied evidence, asking for clarification when variant details or intended analysis are unspecified. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache 2.0 <br>
## Use Case: <br>
Developers and life-science researchers use this skill to audit supplied CodonFM source revisions, validate coding-variant inputs, and prepare or execute supported Encodon masked-codon scoring with separate execution approval. Scores are research signals, not clinical diagnoses or predictions of expression direction. <br>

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
- [Skill definition and scoring workflow](SKILL.md) <br>
- [CodonFM evaluation source snapshot notice](evals/files/codonfm_source.NOTICE.txt) <br>
- [Skill Benchmark: codonfm-score](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Analysis, Shell commands, Files] <br>
**Output Format:** [Concise text reports with source citations and shell command blocks; NumPy .npy arrays when inference runs] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Preparation reports include per-row input validation, the complete scoring command, all four expected output filenames, and the LLR definition and sign interpretation. Successful inference writes ref_likelihoods_merged.npy, alt_likelihoods_merged.npy, likelihood_ratios_merged.npy, and ids_merged.npy; align scores using the IDs. LLR is log p(ref_codon) minus log p(alt_codon), so a larger positive value means the alternate codon is less probable in context. State whether inference ran and report numerical scores only when execution produced them.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
3 evaluation tasks (2 positive, 1 negative) <br>

## Evaluation Metrics Used: <br>
### Benchmark dimensions

- **Overall:** The benchmark reports an overall score and gates its overall verdict on every configured dimension passing for at least one supported agent; diagnostic lift does not override that gate.
- **Security:** Whether the skill is safe to use, scored entirely from `security`.
- **Correctness:** Whether the answer is correct, scored entirely from `accuracy`.
- **Discoverability:** Whether the right skill was loaded when needed, scored entirely from `skill_execution`; this dimension is not applicable to the no-skill baseline.
- **Effectiveness:** Whether the skill helped complete the task, computed as 50% `goal_accuracy` and 50% `behavior_check`.
- **Efficiency:** Whether the run avoided wasted tool calls and token usage, computed as 50% `skill_efficiency` and 50% `token_efficiency`. Positive-case routing is scored under Discoverability, not Efficiency. A negative case without a routing target is N/A. Unavailable sources are omitted, remaining weights are renormalized, and the dimension is marked partial.

### Underlying signals

- `security`: Checks unsafe operations, secret leakage, and unauthorized access.
- `skill_execution`: Checks whether the expected skill was selected, decoys were avoided, and the workflow executed.
- `skill_efficiency`: Measures tool-call productivity; this is the legacy wire identifier, not a routing measure.
- `accuracy`: Checks final-answer correctness against the reference answer.
- `goal_accuracy`: Checks whether the user's goal was achieved.
- `behavior_check`: Checks adherence to expected workflow behavior.
- `token_efficiency`: Uses actual uncached prompt plus completion token usage and contributes 50% of Efficiency.

### Thresholds and comparisons

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and NEUTRAL between those bands. The 50% per-attempt pass threshold is a separate task gate. Baseline means the same task attempted without the target skill; uplift is the difference between displayed scores in percentage points. Shared-source comparisons use identical signals and weights across conditions and do not replace full dimension scores or change the publication verdict.

### Token usage measures

The token table reports actual Tier 3 usage for each observed agent/case pair and both conditions. Total tokens equal prompt plus completion, with cached reads already included in prompt tokens. Efficiency instead uses `(prompt - cached) + completion`. Delta is with-skill minus without-skill usage; percentage change is `100 * (with - without) / without`, so negative values indicate fewer tokens. Coverage records observed attempts and is never estimated. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ✅ **Overall verdict: PASS — Recommended for publication**

**Publication Recommendation**

Recommended for publication based on the completed evaluation evidence in this report.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 95.6% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 100.0% → 100.0% (±0.0 points) |
| Correctness | 100.0% → 100.0% (±0.0 points) |
| Discoverability | 85.0% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 94.5% → 100.0% (+5.5 points) |
| Efficiency | 93.2% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

A partial dimension was calculated from only the available configured signals; review the detailed report before relying on it.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 85.5% → 86.3% (+0.8 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not determined (no version metadata found) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
