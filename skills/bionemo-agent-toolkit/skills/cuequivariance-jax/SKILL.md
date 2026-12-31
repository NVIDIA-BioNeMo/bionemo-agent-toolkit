---
name: cuequivariance-jax
description: Use for cuEquivariance JAX tasks including local checks, numerical examples and optional package installation in a temporary environment.
license: Apache-2.0
permissions:
  - file_write
  - network
  - shell
metadata:
  author: Mario Geiger <mgeiger@nvidia.com>
  tags: "jax, equivariance, tensor-products, layouts, flax"
---

# cuEquivariance in JAX

## Purpose

Execute `cuequivariance` (`cue`) descriptors with `cuequivariance_jax` (`cuex`). Preserve the project's framework and devices. Custom representations use core `cuequivariance`; PyTorch modules use `cuequivariance_torch`.

## Inputs

Required inputs include the operation and SO3/O3 irreps. Derive operand sizes and output irreps from the descriptor. Graphs also need indices and destination count. Optional inputs include layout, batch axes, dtype, device and weight sharing. Honor specified values and state any defaults.

## Instructions

1. **Honor the requested action.** A request to write and run, test or verify a local example authorizes that script, its necessary local imports and numerical checks. Explain the planned check briefly and proceed without asking again. For guidance alone, explain the API. Respect any code-only or no-execution restriction.
2. **Use the existing environment first.** Prefer the project's active interpreter or its trusted `.venv/bin/python`. If dependencies are available, go directly to [Examples](#examples). A normal run needs no installation, network access, separate smoke test or repeated probes.
3. **Run the requested computation.** Combine the shared imports and the matching recipe into one standalone script. Substitute the requested irreps, filters, shapes and layout throughout. For CPU, set `cueq_python` to the selected interpreter path and run `JAX_PLATFORMS=cpu "$cueq_python" -Bu check.py` using a fresh script path. Keep assertions enabled. Do not substitute an import check or a different calculation.
4. **Record what passed.** Wait for the process to finish, including after a tool yields. Return the runnable script or its path, exact command, exit status, backend, observed shapes, errors and tolerances or exact comparisons. Include every requested block and check. Only report success after assertions pass. On failure, diagnose the specific error, fix it and rerun the affected check. Identify anything still unverified.

Limit local writes to the requested script and necessary temporary files. Prefer synthetic, deterministic inputs. Keep credentials, private paths and user data out of scripts, logs and reports. Never recursively delete directories.

## Prerequisites and environment recovery

Use this diagnostic once for environment questions or failed imports. It runs local code. Inspect the interpreter path locally and report only package versions, missing module names and devices. For NNX include `"flax.nnx"` in the same loop.

```python
import importlib
import sys

print("python:", sys.version.split()[0])
available, import_errors = {}, {}
for name in ("jax", "cuequivariance", "cuequivariance_jax"):
    try:
        module = importlib.import_module(name)
        available[name] = module
        print(name, getattr(module, "__version__", "unknown"))
    except (ImportError, OSError) as error:
        import_errors[name] = type(error).__name__
print("import errors:", import_errors)
if "jax" in available:
    print("devices:", available["jax"].devices())
```

Prefer the project lockfile or [CPU requirements](scripts/requirements.txt). These CPU pins support Python 3.11. JAX 0.11.1 and Flax 0.12.10 require Python 3.12 or newer. Check execution as well as imports. With cuEquivariance 0.13.0, JAX 0.12.0 can fail during polynomial execution with a `segmented_polynomial_dce` argument-count error.

**Optional installation warning.** Leave the block disabled unless the user explicitly approves the package list, source and temporary installation. Only then change the local `cueq_setup_approved` value to `yes` for this run. It creates a temporary environment, downloads packages with pip, executes third-party code and writes to the pip cache. Use an unprivileged account and approved package sources. Reuse this environment for reruns. This Linux example assumes pip 22.3+ and sets the backend for the child process only.

```bash
cueq_setup_approved=no
if [[ "$cueq_setup_approved" == yes ]]; then
    set -eu
    cueq_python=$(python3 -c 'import sys; print(sys.executable)')  # Use the selected Python here.
    cueq_jax_env=$(mktemp -d "${TMPDIR:-/tmp}/cueq-jax.XXXXXX")
    "$cueq_python" -m venv --without-pip "$cueq_jax_env"
    "$cueq_python" -m pip --python "$cueq_jax_env" install --cert "${PIP_CERT:-/etc/ssl/certs/ca-certificates.crt}" -q \
        "jax==0.10.2" "cuequivariance==0.13.0" "cuequivariance-jax==0.13.0"
    cueq_python="$cueq_jax_env/bin/python"
    JAX_PLATFORMS=cpu "$cueq_python" -c 'import jax, cuequivariance_jax; print("setup complete:", jax.__version__, cuequivariance_jax.__version__, jax.devices())'
else
    printf '%s\n' 'Setup skipped. Package installation requires approval.' >&2
fi
unset cueq_setup_approved
```

Use `-r` with prescribed requirements or add `flax==0.12.7` for NNX. Without pip, use installed `uv`. Keep TLS verification and the system or approved [PIP_CERT](https://pip.pypa.io/en/stable/topics/https-certificates/) bundle. Diagnose failures before retrying. Report blocked checks if a compatible interpreter or trusted source is unavailable.

### Optional isolated layout check

This small layout check is only for verifying the environment. The full numerical examples below have their own assertions. Use a trusted absolute `cueq_python` path.

**Temporary files.** This local run writes a synthetic script, its output and exit status to a private temporary directory. Inspect the output locally and redact private paths before sharing.

```bash
set -eu
# This example writes check.py, output.txt and exit-code.txt in a new temporary directory.
case "${cueq_python:-}" in /*) test -x "$cueq_python" ;; *) exit 2 ;; esac
cueq_run=$(mktemp -d "${TMPDIR:-/tmp}/cueq-check.XXXXXX")
printf 'run directory: %s\n' "$cueq_run"
cat >"$cueq_run/check.py" <<'PY'
import jax
import jax.numpy as jnp
import cuequivariance as cue
from cuequivariance_jax import ir_dict
assert jax.default_backend() == "cpu"
irreps = cue.Irreps("SO3", "2x1")
values = jnp.arange(6.0)
blocks = ir_dict.flat_to_dict(irreps, values, layout="ir_mul")
assert jnp.array_equal(blocks[cue.SO3(1)], values.reshape(3, 2).T)
print("JAX CPU layout passed")
PY
cueq_status=0
JAX_PLATFORMS=cpu "$cueq_python" -Bu "$cueq_run/check.py" >"$cueq_run/output.txt" 2>&1 || cueq_status=$?
printf '%s\n' "$cueq_status" >"$cueq_run/exit-code.txt"
tail -n 30 "$cueq_run/output.txt"
test "$cueq_status" -eq 0
```

## Limitations and backend selection

| Route | Supported use |
| --- | --- |
| `segmented_polynomial(..., method="naive")` | Portable JAX execution, including CPU, JIT, gradients, and vmap. |
| `cuex.nnx.IrrepsLinear` | CPU/GPU channel mixing within matching irreps using JAX einsum. |
| `cuex.nnx.SphericalHarmonics` | CPU/GPU; normalizes vectors and uses the naive polynomial implementation. |
| `method="uniform_1d"` | CUDA; uniform segment shapes within each operand and a single mode after preparation. |
| `method="indexed_linear"`, `cuex.nnx.IrrepsIndexedLinear` | CUDA indexed linear route, using `cuex.Repeats`; not the ordinary CPU linear layer. |

CPU routes need no GPU dependencies. Moving arrays to CPU leaves the method unchanged. CUDA requires compatible JAX/GPU/kernel builds. NNX spherical harmonics normalize vectors. Use positive `eps` if zero vectors are possible.

## Examples

For a runnable CPU example, save these imports followed by **one** selected block in the same script. Use `method="naive"` on CPU. Only the NNX example requires Flax. Select dense tensor products for shared weights and gradients, split polynomials for dictionary operands, dictionary layouts for flat conversions, or Flax NNX for channel mixing. Construct descriptors outside transformed functions. Enable x64 before creating arrays.

```python
import jax
jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp
import numpy as np
import cuequivariance as cue
import cuequivariance_jax as cuex
from cuequivariance_jax import ir_dict

dtype = jnp.float64
assert jax.default_backend() == "cpu" and jax.config.x64_enabled
print("devices:", jax.devices(), "JAX:", jax.__version__, "x64:", jax.config.x64_enabled)
```

### Spherical harmonics without Flax

This evaluates the **raw polynomial**; normalize vectors for unit-direction harmonics. O3 keys retain parity; SO3 keys do not.

```python
desc = cue.descriptors.spherical_harmonics_ir_dict(cue.O3(1, -1), [0, 1, 2])
vectors = jnp.array([[0.3, -0.7, 1.1], [1.2, 0.4, -0.2]], dtype=dtype)
values = cuex.segmented_polynomial(
    desc.polynomial, [vectors],
    [jax.ShapeDtypeStruct(vectors.shape[:-1] + (op.size,), dtype)
     for op in desc.polynomial.outputs],
    method="naive",
)
(irreps_out,) = desc.output_irreps
harmonics = {
    ir: value.reshape(vectors.shape[:-1] + (mul, ir.dim))
    for (mul, ir), value in zip(irreps_out, values, strict=True)
}
for actual, expected in zip(values, desc.polynomial(np.asarray(vectors)), strict=True):
    np.testing.assert_allclose(actual, expected, rtol=1e-12, atol=1e-12)
assert {ir.l: v.shape for ir, v in harmonics.items()} == {
    0: (2, 1, 1), 1: (2, 1, 3), 2: (2, 1, 5),
}
print("Harmonics match NumPy at rtol=atol=1e-12:", {str(ir): v.shape for ir, v in harmonics.items()})
```

### Dictionary layouts and exact round trips

`flat_to_dict(..., layout="ir_mul")` produces `(..., mul, ir.dim)` blocks. **`dict_to_flat` has no layout argument and emits `mul_ir`.** Return to `ir_mul` by transposing each block, not reshaping the whole array.

Explain the **unique-irrep key precondition**, even for regrouped inputs. Regroup duplicate blocks **with their data** using `RepArray.regroup()`; changing only metadata corrupts alignment. The round trip below recovers the regrouped buffer. Recovering an ungrouped order also needs its original block arrangement.

```python
def ir_mul_to_dict(irreps, flat):
    # Merge duplicate irrep keys and reorder their data together.
    data = cuex.RepArray(cue.IrrepsAndLayout(irreps, cue.ir_mul), flat).regroup()
    return data.irreps, ir_dict.flat_to_dict(data.irreps, data.array, layout="ir_mul")

def dict_to_ir_mul_flat(irreps, blocks):
    return jnp.concatenate([
        blocks[ir].swapaxes(-1, -2).reshape(
            blocks[ir].shape[:-2] + (mul * ir.dim,)
        )
        for mul, ir in irreps
    ], axis=-1)

irreps = cue.Irreps("SO3", "3x0 + 2x1").regroup()
batch = (2, 3)
flat_ir = jnp.arange(np.prod(batch) * irreps.dim).reshape(batch + (irreps.dim,))
irreps, blocks = ir_mul_to_dict(irreps, flat_ir)
offset = 0
expected_mul = []
for mul, ir in irreps:
    size = mul * ir.dim
    source = np.asarray(flat_ir[..., offset:offset + size])
    expected = source.reshape(batch + (ir.dim, mul)).swapaxes(-1, -2)
    assert blocks[ir].shape == batch + (mul, ir.dim)
    np.testing.assert_array_equal(blocks[ir], expected)
    expected_mul.append(expected.reshape(batch + (size,)))
    print("exact block:", str(ir), blocks[ir].shape)
    offset += size
flat_mul = ir_dict.dict_to_flat(irreps, blocks)
np.testing.assert_array_equal(flat_mul, np.concatenate(expected_mul, axis=-1))
restored_blocks = ir_dict.flat_to_dict(irreps, flat_mul, layout="mul_ir")
for ir in blocks:
    np.testing.assert_array_equal(restored_blocks[ir], blocks[ir])
np.testing.assert_array_equal(dict_to_ir_mul_flat(irreps, restored_blocks), flat_ir)
print("Exact mul_ir packing and ir_mul reconstruction:", flat_ir.shape)
```

`ir_dict.assert_mul_ir_dict` checks block conventions. `mul_ir_dict(irreps, data)` broadcasts a template to keys without inferring feature dimensions.

### Dense polynomial: broadcasting, JIT, and a gradient

`segmented_polynomial` takes/returns lists. Channelwise products put weights first; shared weights need **no batch axis**. Broadcast leading input axes. `filter_irreps_out` selects types, not multiplicities; `e.inputs`/`e.outputs` carry dense operand layouts.

```python
e = cue.descriptors.channelwise_tensor_product(
    cue.Irreps("SO3", "3x0 + 3x1"), cue.Irreps("SO3", "0 + 1"),
    [cue.SO3(0), cue.SO3(1)],
)
poly = e.polynomial
rng = np.random.default_rng(7)
w = jnp.asarray(rng.normal(size=poly.inputs[0].size))
x = jnp.asarray(rng.normal(size=(3, 1, poly.inputs[1].size)))
y = jnp.asarray(rng.normal(size=(1, 2, poly.inputs[2].size)))

def run(weights, a, b):
    batch = np.broadcast_shapes(weights.shape[:-1], a.shape[:-1], b.shape[:-1])
    return cuex.segmented_polynomial(
        poly, [weights, a, b],
        [jax.ShapeDtypeStruct(batch + (op.size,), jnp.result_type(weights, a, b))
         for op in poly.outputs],
        method="naive",
    )[0]

assert w.ndim == 1 and len(poly.outputs) == 1
batch = np.broadcast_shapes(x.shape[:-1], y.shape[:-1])
w_np, x_np, y_np = map(np.asarray, (w, x, y))
reference = e(w_np, x_np, y_np)[0]
eager, compiled = run(w, x, y), jax.jit(run)(w, x, y)
np.testing.assert_allclose(eager, reference, rtol=1e-12, atol=1e-12)
np.testing.assert_allclose(compiled, reference, rtol=1e-12, atol=1e-12)
assert eager.shape == compiled.shape == reference.shape == batch + (poly.outputs[0].size,)
assert eager.dtype == compiled.dtype == dtype
gradient = jax.grad(lambda v: jnp.sum(run(v, x, y) ** 2))(w)
index = int(jnp.argmax(jnp.abs(gradient)))
assert abs(gradient[index]) > 1e-8
epsilon = 1e-5
delta = np.zeros_like(w_np)
delta[index] = epsilon
loss_plus = np.sum(e(w_np + delta, x_np, y_np)[0] ** 2)
loss_minus = np.sum(e(w_np - delta, x_np, y_np)[0] ** 2)
finite_difference = (loss_plus - loss_minus) / (2 * epsilon)
np.testing.assert_allclose(gradient[index], finite_difference, rtol=1e-6, atol=1e-7)
print("shape:", eager.shape, "eager/JIT max errors:",
      float(jnp.max(abs(eager - reference))), float(jnp.max(abs(compiled - reference))))
print("NumPy agreement rtol=atol=1e-12. Weight", index, "gradient / finite difference:",
      float(gradient[index]), finite_difference, "rtol=1e-6 atol=1e-7")
```

For gather/scatter, supply one `indices` entry per operand, inputs then outputs; `None` means unindexed. Output indices need a destination shape; repeated destinations accumulate. Verify against explicit edgewise summation.

### Split irrep polynomials on CPU

`channelwise_tensor_product_ir_dict` returns an `IrDictPolynomial`. Follow `input_irreps` order: weights, features, second input; each `(mul, ir)` is one operand. Follow `output_irreps` for outputs. These descriptors use `ir_mul`: transpose blocks before flattening; reverse on outputs. There is no `ir_dict.equivariant_polynomial` API.

```python
def split_naive(desc, groups):
    assert len(groups) == len(desc.input_irreps)
    for irreps, group in zip(desc.input_irreps, groups, strict=True):
        assert len(group) == len(irreps)
        for mul, ir in irreps:
            assert group[ir].shape[-2:] == (mul, ir.dim)
    operands = [
        group[ir].swapaxes(-1, -2).reshape(group[ir].shape[:-2] + (mul * ir.dim,))
        for irreps, group in zip(desc.input_irreps, groups)
        for mul, ir in irreps
    ]
    batch = np.broadcast_shapes(*(v.shape[:-1] for v in operands))
    poly = desc.polynomial
    assert [v.shape[-1] for v in operands] == [op.size for op in poly.inputs]
    specs = [jax.ShapeDtypeStruct(batch + (op.size,), jnp.result_type(*operands))
             for op in poly.outputs]
    outputs = cuex.segmented_polynomial(poly, operands, specs, method="naive")
    assert len(outputs) == len(specs)
    for output, spec in zip(outputs, specs, strict=True):
        assert output.shape == spec.shape and output.dtype == spec.dtype
    values = iter(outputs)
    return tuple({
        ir: next(values).reshape(batch + (ir.dim, mul)).swapaxes(-1, -2)
        for mul, ir in irreps
    } for irreps in desc.output_irreps)

desc = cue.descriptors.channelwise_tensor_product_ir_dict(
    cue.Irreps("SO3", "3x0 + 3x1"), cue.Irreps("SO3", "0 + 1"),
    [cue.SO3(0), cue.SO3(1)],
)
rng = np.random.default_rng(8)
groups = [
    {ir: jnp.asarray(rng.normal(size=batch + (mul, ir.dim))) for mul, ir in irreps}
    for irreps, batch in zip(desc.input_irreps, [(), (3, 1), (1, 2)], strict=True)
]
(result,) = split_naive(desc, groups)
# Build the NumPy operands independently, indexing component first, then channel.
numpy_inputs = []
for irreps, group in zip(desc.input_irreps, groups, strict=True):
    for mul, ir in irreps:
        value = np.asarray(group[ir])
        numpy_inputs.append(np.concatenate([value[..., k] for k in range(ir.dim)], axis=-1))
batch = np.broadcast_shapes(*(a.shape[:-1] for a in numpy_inputs))
expected = desc.polynomial(*numpy_inputs)
assert len(result) == len(expected) == len(desc.output_irreps[0])
for (mul, ir), flat in zip(desc.output_irreps[0], expected, strict=True):
    assert result[ir].shape == batch + (mul, ir.dim)
    reference = np.stack(np.split(flat, ir.dim, axis=-1), axis=-1)
    np.testing.assert_allclose(result[ir], reference, rtol=1e-12, atol=1e-12)
    print("output:", str(ir), result[ir].shape, "max error:",
          float(jnp.max(abs(result[ir] - reference))), "rtol=atol=1e-12")
```

### Flax NNX layers

`IrrepsLinear` requires regrouped irreps and `nnx.Rngs`. It mixes matching-irrep channels with `scale / sqrt(mul_in)` normalization; unmatched outputs are zero. Read `nnx.Param` weights with `[...]`. Row vectors rotate as `x @ D.T`.

```python
from flax import nnx
from cuequivariance_jax import nnx as cue_nnx

irreps_in = cue.Irreps("SO3", "3x0 + 2x1").regroup()
irreps_out = cue.Irreps("SO3", "2x0 + 4x1 + 2").regroup()
scale = 0.7
linear = cue_nnx.IrrepsLinear(irreps_in, irreps_out, scale=scale, dtype=dtype, rngs=nnx.Rngs(9))
rng = np.random.default_rng(10)
features = {ir: jnp.asarray(rng.normal(size=(2, mul, ir.dim))) for mul, ir in irreps_in}
output = linear(features)
assert set(output) == {ir for mul, ir in irreps_out}
for mul_out, ir in irreps_out:
    assert output[ir].shape == (2, mul_out, ir.dim)
    if ir not in features:
        np.testing.assert_array_equal(output[ir], np.zeros(output[ir].shape))
        print("unmatched irrep:", str(ir), "all zero:", output[ir].shape)
        continue
    values = np.asarray(features[ir])
    weights = np.asarray(linear.w[str(ir)][...])
    mul_in = values.shape[-2]
    assert weights.shape == (mul_in, mul_out)
    factor = scale / np.sqrt(mul_in)
    expected = factor * np.einsum("...ui,uv->...vi", values, weights)
    np.testing.assert_allclose(output[ir], expected, rtol=1e-12, atol=1e-12)
    print("irrep:", str(ir), "scale/sqrt(mul_in):", factor,
          "reference max error:", float(jnp.max(abs(output[ir] - expected))))
rotation = np.array([0.3, -0.2, 0.1])
rotated_output = linear({ir: v @ ir.exp_map(rotation, []).T for ir, v in features.items()})
for ir, value in output.items():
    expected = value @ ir.exp_map(rotation, []).T
    np.testing.assert_allclose(rotated_output[ir], expected, rtol=1e-12, atol=1e-12)
    print("output:", str(ir), value.shape, "rotation max error:",
          float(jnp.max(abs(rotated_output[ir] - expected))))
print("Normalization and rotation passed at rtol=atol=1e-12")
```

`IrrepsNormalize(eps=..., scale=..., skip_scalars=...)` uses squared component norms averaged over multiplicities. `MLP(layer_sizes=..., activation=..., dtype=..., rngs=...)` uses scalar features and fan-in normalization. CUDA indexed-linear species counts must match grouped rows and sum to batch size.

### Dense RepArray interface

Use descriptor representation metadata. A single output returns one `RepArray`: `.array` holds data; `.reps` maps axes to representations.

```python
e = cue.descriptors.fully_connected_tensor_product(
    cue.Irreps("SO3", "2x0 + 1"), cue.Irreps("SO3", "0 + 1"),
    cue.Irreps("SO3", "0 + 2x1"),
)
keys = jax.random.split(jax.random.key(11), len(e.inputs))
inputs = [cuex.randn(key, rep, (2,), dtype) for key, rep in zip(keys, e.inputs)]
output = cuex.equivariant_polynomial(e, inputs, method="naive")
np.testing.assert_allclose(output.array, e(*(np.asarray(v.array) for v in inputs))[0],
                           rtol=1e-12, atol=1e-12)
print("RepArray shape:", output.shape, "devices:", output.array.devices())
```

## CUDA preparation and message passing

Prepare compatible dense descriptors with `e.squeeze_modes().flatten_coefficient_modes()` before `equivariant_polynomial(..., method="uniform_1d")`. Segment shapes must be uniform within each operand. Splitting by irrep still requires layout conversion.

`ir_dict.segmented_polynomial_uniform_1d(poly, inputs, outputs, input_indices=..., output_indices=...)` needs leaves shaped `(..., op.num_segments, *op.segment_shape)`, distinct from `(..., mul, ir.dim)`. For `_ir_dict` operands, transpose/flatten as in `split_naive`, then reshape using segment metadata. Match leaf order to operand order and output specs to segment suffixes. Reverse conversions before `IrrepsLinear`.

GNN weights belong to edges, features to nodes, harmonics to edge directions. Gather by senders, scatter by receivers, and size output by destination count. Initialize learned weights/edge networks once in the NNX initializer; split RNG keys for independent inputs. Source examples: `cuequivariance_jax/examples/nequip_nnx.py` and `mace_nnx.py`.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `ensurepip` unavailable | Use a new unique directory, `--without-pip`, and host pip `--python`; preserve partial environments. |
| Missing CUDA kernels on CPU | Select `naive` or ordinary NNX layers. |
| Float64 truncated / numerical mismatch | Check early x64, identical operands, dtype/normalization, layout, and operand order. |
| Dictionary mismatch | Regroup data with metadata; transpose per block. `dict_to_flat` emits `mul_ir`. |
| Missing output / bad broadcast | Specify every output; broadcast leading axes including weights. |
| Missing API / unexpected keyword | Inspect that installed symbol's signature/source and version. |

Locate source via `cuex.__file__`; relevant files are `ir_dict.py`, `nnx.py`, `equivariant_polynomial.py`, `rep_array/rep_array_.py`, and `segmented_polynomials/segmented_polynomial*.py`. API docs: https://docs.nvidia.com/cuda/cuequivariance/.
