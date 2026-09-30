# Vendored code and documents — provenance

`build.py` used to import from three places outside this repository. Those modules are
copied here so the build no longer depends on anything but this repository and the
prepared inputs (`KHEPRI_PREP`, see README "Reproduce"). Copied 2026-09-30.

## Modules in `vendor/`

| File here | Origin | State of the origin | sha256 of origin | Change made here |
|---|---|---|---|---|
| `vendor/khepri/factors.py` | `avalyset/khepri` `src/khepri/factors.py` at tag `v1.4` (commit `a208747`) | tracked, tagged, archived as 10.5281/zenodo.22684380 | `7894ad041d3c68c826fb07ffdc6382b46153afbf18e684ddb6ac5dfef542a5bb` | none |
| `vendor/khepri/__init__.py` | same repository, `src/khepri/__init__.py` at `a208747` | tracked, tagged | `86b7c9be41b67be0efcffbb9e467af817309f0bb9451c71bff1c4362341a76a7` | none (note: it reads `__version__ = "1.3.0"` at tag v1.4) |
| `vendor/kryssjekk_tracing.py` | `~/khepri/v2/kryssjekk_tracing.py` | **untracked** working file in the author's checkout of `avalyset/khepri`, never committed | `9cb8ae5318f1b31587d769ba3c1a5c4f441456d768d93eba4e35516e23ebf6cc` | one line removed: `sys.path.insert(0, os.path.expanduser("~/khepri-data/flowtracing"))` |
| `vendor/factors_v2.py` | `~/khepri/v2/factors_v2.py` | **untracked**, never committed | `e3fddb6a105333ea3e2450a24e51d6b8d97beb9ef33c980093b6700e0fc7f687` | one line removed: `sys.path.insert(0, os.path.expanduser("~/khepri/src"))` |
| `vendor/regiondef.py` | `~/khepri-data/flowtracing/regiondef.py` | outside any git repository | `f7e72d6366b209fbea8ad078f271070b4764315e6b491a39247df8c253a0b1ab` | none |

The removed lines pointed into the author's home directory. With them gone, the modules
resolve each other and `khepri.factors` from `vendor/`, which `build.py` puts first on
`sys.path`. `kryssjekk_tracing.PREP` keeps its original default and is overridden by
`build.py` from `KHEPRI_PREP` when that is set.

**Which `factors.py`.** The v2.0.0/v2.0.1 build imported `~/khepri/src/khepri/factors.py`
from a working tree on branch `v2-dev-dk-fi` (sha256 `89cc93f8360e4674e3160010970c885bb787c23edd50360f584acb4ccd1f2f04`,
identical to that branch's commit `a1403e3`). That file has the same thirteen factors with
the same values as v1.4. Its exclusion list adds `Fossil Peat`, which changes nothing,
because a type without a factor is excluded in any case. The published v1.4 file is
vendored here instead, and the rebuild below tests that the choice makes no difference.

Third-party imports: `numpy`, `pandas`, and `entsoe` (entsoe-py, only
`entsoe.mappings.Area` in `regiondef.py`); versions in `requirements.txt`.

## Documents in `docs/decisions/`

Copied from the author's checkout of `avalyset/khepri` (branch `v2-dev-dk-fi`, HEAD
`a1403e3`) as they stood on 2026-09-30. None of the three versions is committed anywhere.

| File | State of the origin | sha256 |
|---|---|---|
| `0010-balansering-forbrukslag.md` | tracked, with **uncommitted** changes (the committed version predates its acceptance) | `a68eb49b5885825e5143d667cb31c6ed42bbaa009a1fe0d7d4bc66932987ae2a` |
| `0015-flow-tracing-metode.md` | **untracked** | `7f107f831c3fe04c0c43cfc3bffb2237185027eccac4e26589b103de09382ec5` |
| `0016-direkte-faktorer.md` | **untracked**, status Proposed | `3f8cbe43846358ebe429e9d10393bd82ad9b09cc57ae089c585e0d5466c62cfb` |

## Not vendored

- The step that prepared `KHEPRI_PREP` from the raw ENTSO-E A75/A11 extracts.
- The scripts that produced `validation/`.

Both live outside this repository. `build.py` does not import them.

## Rebuild check (2026-09-30)

Fresh `git clone --branch fix/reproducible-build` into an empty temporary directory, run
with `HOME` set to an empty directory (so no path in the author's home can be reached),
`KHEPRI_PREP=/Volumes/Vault/khepri-data/flowtracing/prep/2025`, Python 3.14.7, numpy 2.4.2,
pandas 3.0.2, entsoe-py 0.8.0. Result: exit 0, 3.2 s, peak RSS 734 MB.

All 14 files `build.py` writes are **byte-identical** to the published v2.0.1 data
(sha256 equal to `SHA256SUMS` at tag `v2.0.1`): `data/annual_2025.csv`,
`data/factor_sets.json` and the 12 files in `data/hourly/`. The vendored v1.4
`factors.py` therefore reproduces what the working-tree `factors.py` produced.
