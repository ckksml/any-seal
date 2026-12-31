# any-seal

[![PyPI version](https://img.shields.io/pypi/v/any-seal)](https://pypi.org/project/any-seal/)
[![Wheels](https://github.com/enkando/any-seal/actions/workflows/wheels.yml/badge.svg?branch=main&event=push)](https://github.com/enkando/any-seal/actions/workflows/wheels.yml?query=branch%3Amain)
[![Microsoft SEAL version](https://img.shields.io/badge/dynamic/regex?url=https%3A%2F%2Fraw.githubusercontent.com%2Fenkando%2Fany-seal%2Fmain%2Fversions.env&search=SEAL_TAG%3Dv%28.%2B%29&replace=%241&label=Microsoft%20SEAL&color=blue)](https://github.com/microsoft/SEAL/releases)
[![Python 3.12 | 3.13 | 3.14 | 3.15](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14%20%7C%203.15-blue)](https://github.com/enkando/any-seal#readme)
[![Platforms: Linux | Windows | macOS](https://img.shields.io/badge/platform-Linux%20%7C%20Windows%20%7C%20macOS-blue)](https://github.com/enkando/any-seal#readme)
[![License: BSD-2-Clause](https://img.shields.io/badge/license-BSD--2--Clause-blue)](https://github.com/enkando/any-seal/blob/main/LICENSE)

[Microsoft SEAL](https://github.com/microsoft/SEAL) for Python, through the bindings
[SEAL-Python](https://github.com/Huelse/SEAL-Python), installed with pip on Linux, Windows and macOS.

It was first made for [ckksml](https://ckksml.org), but it does not depend on it and can be used in any
project. It is not an official package of Microsoft SEAL or SEAL-Python.

The `seal-python` package on PyPI has wheels for Linux x86-64, Windows and Apple silicon. This repository compiles
the same bindings, on a newer release of SEAL, for more systems:

| System | Python |
|---|---|
| Linux x86-64, glibc 2.28 or later (Ubuntu 20.04+, Debian 11+, RHEL 8+) | 3.12, 3.13, 3.14, 3.15 |
| Linux ARM64, glibc 2.28 or later | 3.12, 3.13, 3.14, 3.15 |
| Windows 10 or later, x86-64 | 3.12, 3.13, 3.14, 3.15 |
| macOS 11 or later, Intel | 3.12, 3.13, 3.14, 3.15 |
| macOS 11 or later, Apple silicon | 3.12, 3.13, 3.14, 3.15 |

## Why this package exists

ckksml had to run on platforms that the official packages do not cover yet. The same wheels are useful elsewhere:

- **SEAL in Python on Linux ARM64 and Intel Macs**, without compiling anything.
- **A recent SEAL**: its bug fixes and faster operations, with the API of `seal-python`.
- **Teaching and workshops**: one `pip install` for a class with different computers.
- **Continuous integration**: tests of a SEAL project on several systems, without building SEAL in each job.
- **ARM servers and boards**, such as AWS Graviton or a 64-bit Raspberry Pi OS.
- **Any SEAL scheme**: everything in SEAL-Python is included, so BFV and BGV as well as CKKS.

Feel free to use it in your project. If it helps you, please leave a star on this repository: it helps other people
find it.

It is not always identical to the official packages: it may combine newer releases, as it does now with SEAL-Python
4.4.0 on SEAL 4.7.3, and when something does not yet build or work on one of the platforms, we may patch it here
first. Such patches are ours, made ahead of the official releases, and are not official; each one is listed, with its
reason, in [patches](https://github.com/enkando/any-seal/blob/main/patches), which has none at the moment. We follow the official releases: a weekly check looks
for new ones, which we then build, test and adopt, dropping the patches they make unnecessary.

Microsoft SEAL and SEAL-Python are the work of their authors: please credit them, and report problems of these wheels
here rather than to them.

## Installation

```bash
pip install any-seal
```

The module is `any_seal`, with the same API as `seal`:

```python
import any_seal as seal

parms = seal.EncryptionParameters(seal.scheme_type.ckks)
parms.set_poly_modulus_degree(8192)
parms.set_coeff_modulus(seal.CoeffModulus.Create(8192, [60, 40, 40, 60]))
context = seal.SEALContext(parms)
```

It can be installed next to `seal-python`, but one process can import only one of the two: both register the same
C++ types. ckksml uses `any-seal` when it is installed.

## Versions

The package version is the Microsoft SEAL release it contains. A rebuild of the same release, for example with newer
SEAL-Python sources, gets a `.postN` suffix. The pinned releases are in [versions.env](https://github.com/enkando/any-seal/blob/main/versions.env).

## How the wheels are built

[.github/workflows/wheels.yml](https://github.com/enkando/any-seal/blob/main/.github/workflows/wheels.yml) uses [cibuildwheel](https://cibuildwheel.pypa.io):

1. [ci/build_seal.py](https://github.com/enkando/any-seal/blob/main/ci/build_seal.py) compiles SEAL at the pinned release, once per platform, as a static library
   without machine-specific instructions, so that the wheels run on any processor of their architecture.
2. [CMakeLists.txt](https://github.com/enkando/any-seal/blob/main/CMakeLists.txt) compiles the SEAL-Python sources against it, once per Python version. Both macOS
   wheels are built on an Intel Mac, the Apple silicon one by cross-compilation.
3. On Windows, delvewheel adds the C++ runtime to the wheel. On the other systems the wheel needs nothing but the
   system's own libraries.
4. Each wheel is installed on a clean machine (Debian containers on Linux, fresh runners on Windows and on Intel and
   Apple silicon Macs), where the [tests of every scheme](https://github.com/enkando/any-seal/blob/main/tests) (CKKS, BFV and BGV) and encrypted predictions with
   ckksml must pass.

A version tag publishes the wheels only if every build and every test passed.
[.github/workflows/upstream.yml](https://github.com/enkando/any-seal/blob/main/.github/workflows/upstream.yml) checks for new releases of SEAL and SEAL-Python every
week, and builds and tests them on a branch.

## Building locally

With git, CMake 3.20+ and a C++17 compiler:

```bash
export SEAL_PREFIX="$HOME/seal" CMAKE_PREFIX_PATH="$HOME/seal"
python ci/build_seal.py
pip install .
pytest tests
```

## License

The packaging in this repository is under the [BSD 2-Clause License](https://github.com/enkando/any-seal/blob/main/LICENSE). The wheels contain Microsoft SEAL and
SEAL-Python (MIT) and code of pybind11 (BSD 3-Clause). Their license texts, and the notices of the code SEAL
includes, are in [licenses](https://github.com/enkando/any-seal/blob/main/licenses) and inside each wheel.
