# OpenFold2 Examples

Hosted requests transmit sequences, alignments and templates to NVIDIA
at `health.api.nvidia.com` using a bearer key and may incur charges.
Check explicit approval for this disclosure before any hosted call.
Keep confidential inputs local. Use only the documented URLs and verify
that localhost serves the intended container. Do not follow redirects or
log secrets, payloads or responses. Reading this guide grants no permission
to run examples, inspect keys or access files.

## Hosted Sequence-Only Smoke Test

This example sends the sequence with a bearer key to the NVIDIA service
and saves `openfold2_response.json` in the current directory. Confirm both
actions before running it in the selected private output directory with
`umask 077`. A pre-existing file stops the write.

```python
import os
import json
from pathlib import Path
import requests

seq = "MTEYKLVVVGAGGVGKSALTIQLIQNHFVDEYDPT"
url = "https://health.api.nvidia.com/v1/biology/openfold/openfold2/predict-structure-from-msa-and-template"
token = os.environ.get("NGC_API_KEY")
if not token or not token.isascii() or not token.isprintable() or any(c.isspace() for c in token):
    raise SystemExit("Set a valid NGC_API_KEY for the hosted request")
headers = {"Content-Type": "application/json"}
headers["Authorization"] = f"Bearer {token}"
payload = {
    "sequence": seq,
    "input_id": "kras_fragment",
    "selected_models": [1],
    "relax_prediction": False,
}
r = requests.post(url, headers=headers, allow_redirects=False, json=payload, timeout=300)
r.raise_for_status()
result = r.json()
response_text = json.dumps(result, indent=2)
if len(response_text.encode("utf-8")) > 64 * 1024 * 1024:
    raise ValueError("Response exceeds the example export limit")
with Path("openfold2_response.json").open("x", encoding="utf-8", newline="") as output:
    output.write(response_text)
print(len(result))
```

## Hosted A3M Payload Only

```python
seq = "MTEYKLVVVGAGGVGKSALTIQLIQNHFVDEYDPT"
payload = {
    "sequence": seq,
    "input_id": "kras_with_msa",
    "selected_models": [1, 2],
    "alignments": {
        "uniref90": {
            "a3m": {
                "alignment": f">query\n{seq}\n>homolog1\nMTEYKLVVVGAGGVGKSALTIQLIQNHFVDEYDPT",
                "format": "a3m",
            }
        }
    },
}
```

## Local Request

```python
import requests

url = "http://localhost:8000/biology/openfold/openfold2/predict-structure-from-msa-and-template"
payload = {
    "sequence": "MTEYKLVVVGAGGVGKSALTIQLIQNHFVDEYDPT",
    "input_id": "local_kras_fragment",
    "selected_models": [1],
}
r = requests.post(url, headers={"Content-Type": "application/json"}, allow_redirects=False, json=payload, timeout=300)
r.raise_for_status()
print(len(r.json()))
```

## Explicit mmCIF Template Skeleton

This pattern only adds fields to an existing payload. It reads
`template.cif` from the working directory, so confirm access to that
file first. Reading a template does not authorize uploading it.

```python
payload["use_templates"] = True
payload["explicit_templates"] = [{
    "structure": Path("template.cif").read_text(),
    "format": "mmcif",
    "name": "template_1",
    "source": "user_provided",
}]
```
