# BioNeMo plugin evaluation suite

This 0.2.4 release candidate has 43 skills and 26 representative offline cases.
The case definitions and fixtures are unchanged from the 0.2.3 candidate.
Codex and Claude each run plugin and baseline variants: 104 planned attempts.
The local RFD4 and Studio cases were removed with those components; the separate
RFD4 NIM client remains bundled. Results must be generated for these exact bytes.

The root evals.json selects this suite instead of the member-suite fallback.
Member cases and fixtures remain available for separate evaluation. The added
codonfm-synthetic-te-preparation case exercises the replacement authored fixture,
CDS extraction, labels and fold-preserving splits. No biological measurements
are represented by that synthetic data.

Coverage includes all five cuPotential skills; CodonFM source inspection and
synthetic fine-tuning preparation; KERMT workflow limits; NIM request preparation;
protein-binder orchestration; Complexa independent-validation filtering; genomics
planning; cuEquivariance and nvMolKit calculations; two unrelated tasks; and an
untrusted project-note security case. This is representative coverage rather
than separate validation of every included skill or backend.

The two expanded CodonFM source trees retain all 47 reviewed files, byte-for-byte
identical to the corresponding codonfm_source.zip entries. Their enclosing
source.LICENSE and source.NOTICE.txt cover the entire snapshot, including the
Dockerfile and run_dev.sh. No snapshot Docker build or shell script is executed.

config.json keeps both agents, both variants, one repetition, concurrency 8 and
no required GPU. Operator credentials, models and managed runtime configuration
remain outside the plugin. No task needs live scientific-service credentials,
package installation or GPU computation. The runtime and Security policy have
not been weakened to accommodate the scope change.

This suite measures local inspection, arithmetic, source review and preparation.
It does not establish GPU/model accuracy, successful scientific training, hosted
NIM behavior, or validation of every scientific workflow. Historical source
provenance is retained in case-provenance.json, with an explicit release-scope
revision and current fixture hashes. Prior generated results and signatures do
not establish verification of this candidate.

Run before evaluation:

    nvcarps plugin precheck ./plugins/nvidia-bionemo --evals
    nvcarps plugin eval ./plugins/nvidia-bionemo --readiness --non-interactive

Then run the configured evaluation and verify its new canonical result before CI.
