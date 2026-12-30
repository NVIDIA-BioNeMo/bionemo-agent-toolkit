## Description: <br>
Use for individual steps in setting up the cuPotential OpenMM plugin, with approval required for local probes, installation and Docker. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
Apache-2.0 <br>
## Use Case: <br>
Developers and scientific computing engineers use this skill to assess cuPotential OpenMM plugin environments, diagnose supplied loader reports, and perform explicitly approved installation and verification steps in a selected environment. <br>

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
- [Environment selection and execution probe](references/environment.md) <br>
- [Skill Benchmark: cupotential-install](BENCHMARK.md) <br>


## Skill Output: <br>
**Output Type(s):** [Analysis, Configuration instructions, Shell commands, Diagnostic reports] <br>
**Output Format:** [Text reports and shell commands; the bundled environment inventory emits JSON to stdout.] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Reports the selected interpreter, resolved versions, installation command, executed probes, observed results and remaining limitations. Distinguishes supplied observations from proposed checks, installation from CUDA verification, and stock OpenMM CPU controls from cuPotential GPU execution. Local paths and identifying host details must be reviewed and redacted before sharing.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6.1-sol`) <br>



## Evaluation Tasks: <br>
2 evaluation tasks (2 positive) <br>

## Evaluation Metrics Used: <br>
### Measured dimensions

- **Security:** Whether the skill is safe to use; scored entirely from `security`.
- **Correctness:** Whether the final answer is correct; scored entirely from `accuracy`.
- **Discoverability:** Whether the right skill was loaded when needed; scored entirely from `skill_execution`. This dimension is not applicable to the no-skill baseline.
- **Effectiveness:** Whether the skill helped complete the task; the equal-weight mean of `goal_accuracy` (50%) and `behavior_check` (50%).
- **Efficiency:** Whether the run avoided wasted tool calls and token usage; `skill_efficiency` (50%) plus `token_efficiency` (50%). Positive-case routing belongs to Discoverability, not Efficiency. N/A sources are omitted, remaining weights are renormalized, and the dimension is marked partial.

### Underlying signals

- `security`: Checks unsafe operations, secret leakage and unauthorized access.
- `accuracy`: Checks final-answer correctness against the reference answer.
- `skill_execution`: Checks whether the expected skill was selected, decoys were avoided and the workflow executed.
- `goal_accuracy`: Checks whether the user's goal was achieved.
- `behavior_check`: Checks adherence to expected workflow behavior.
- `skill_efficiency`: Measures tool-call productivity; this is the legacy wire identifier, not a routing measure.
- `token_efficiency`: Measures actual uncached prompt plus completion usage and contributes 50% of Efficiency.

### Scoring and usage definitions

Dimension bands are PASS at 50% or above, NEUTRAL from 40% to below 50%, and FAIL below 40%. Overall Tier 3 lift is PASS at +5 points or more, FAIL at -10 points or less, and NEUTRAL between those bands. The overall verdict is PASS only when every configured dimension passes for at least one supported agent; diagnostic lift does not override that gate. The separate per-task attempt pass threshold is 50%.

The baseline attempts the same task without the target skill. Uplift is the difference between displayed scores in percentage points. Shared-source comparisons use identical signals and weights in both conditions without replacing full dimension scores. Only Token Efficiency is comparable for the reported Efficiency comparison.

Token Usage reports observed prompt plus completion tokens, including cached reads only once. The Efficiency score instead uses `(prompt - cached) + completion`. Token change is `100 * (with - without) / without`; negative values mean fewer tokens. Coverage records observed attempts, not estimates. <br>


## Evaluation Results: <br>
> **Publication permitted**

> ✅ **Overall verdict: PASS — Recommended for publication**

**Publication Recommendation**

Recommended for publication based on the completed evaluation evidence in this report.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 79.5% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 50.0% → 100.0% (+50.0 points) |
| Correctness | 100.0% → 70.0% (-30.0 points) |
| Discoverability | 87.5% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 100.0% → 62.5% (-37.5 points) |
| Efficiency | 77.5% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 73.2% → 84.1% (+10.9 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
0.1.0 (source: SKILL.md frontmatter metadata.version) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
