# Bundled Proteina-Complexa resources

Source: NVIDIA-BioNeMo/Proteina-Complexa, full commit
`6a4ec481bd0aec0b91511958f429c8486685ec44`.

- `reference/hardware.md`: `.claude/skills/_shared/reference/hardware.md`.
- `scripts/preflight.sh`: `.claude/skills/_shared/scripts/preflight.sh`.
- `scripts/write_manifest.py`: `.claude/skills/_shared/scripts/write_manifest.py`.

The toolkit adds SPDX and source headers. The Bash preflight uses exported
values by default. It parses a single, explicitly selected local configuration
file as data and restricts variable expansion to named keys, HOME and PWD.
The report omits raw paths and machine identifiers. The preflight requires
Bash 4+ and Python 3.

The local manifest writer inspects Git metadata directly. It records only the
revision when available, a timestamp, a skill name and optional relative CSV
names. It omits commands, configuration contents and checkpoint hashes. Both
helpers require a new private report file and refuse to overwrite it.
No helper fetch is required at runtime.

License: Apache-2.0, as declared in the upstream `licenses/license_code.txt`;
the full license is included in the plugin's root `LICENSE-APACHE-2.0`.

Original upstream SHA-256 digests before the listed packaging adaptations:

- `preflight.sh`: `f07db96444dc214698f439644b6e63d2456ba1d64bcde00b7959c873b714224a`
- `write_manifest.py`: `6419e0d6dbdf02cfccf4a0e0b68b923bfebe1dae093e298279256df3e9a46934`
- `hardware.md`: `0f0527cc22484dadb857f74fadd76bd2b40b6fa23f3573959a8a3b9117bd6c93`
