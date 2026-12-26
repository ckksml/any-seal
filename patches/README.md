# Patches

There are no patches at the moment: the wheels are built from the official sources of the releases in
[versions.env](../versions.env).

Patches listed here are **not official patches** of Microsoft SEAL or SEAL-Python. We write them to have a platform
working before the official release covers it, and the authors have not reviewed them. When an official release makes
a patch unnecessary, we remove the patch and use the official code.

`ci/build_seal.py` applies `SEAL/*.patch` to Microsoft SEAL and `SEAL-Python/*.patch` to SEAL-Python before the build,
on every platform, and stops if one no longer applies. Each patch gets a row here with the release it applies to, its
reason and its effect on results.
