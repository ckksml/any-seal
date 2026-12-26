"""Builds the static SEAL library into $SEAL_PREFIX and fetches the SEAL-Python sources into build-src/.

Both at the releases pinned in versions.env. cibuildwheel runs it once per platform (before-all); the Python
extension is then built for every Python version against this library (CMakeLists.txt). Needs git, CMake and a C++17
compiler.
"""

import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "build-src"


def run(*command):
    print("+", *command, flush=True)
    subprocess.run([str(part) for part in command], check=True)


def clone(repo, tag, target):
    run("git", "clone", "--quiet", "--depth", "1", "--branch", tag, f"https://github.com/{repo}.git", target)


def _writable(function, path, _):
    """git marks its object files read-only, which stops rmtree on Windows."""
    os.chmod(path, stat.S_IWRITE)
    function(path)


def main():
    prefix = os.environ.get("SEAL_PREFIX")
    if not prefix:
        sys.exit("set SEAL_PREFIX to the installation directory")
    pins = dict(re.findall(r"^([A-Z_]+)=(\S+)$", (ROOT / "versions.env").read_text(encoding="utf-8"), re.MULTILINE))
    if SRC.exists():
        shutil.rmtree(SRC, onerror=_writable)
    SRC.mkdir()
    clone("microsoft/SEAL", pins["SEAL_TAG"], SRC / "SEAL")
    clone("Huelse/SEAL-Python", pins["SEAL_PYTHON_TAG"], SRC / "SEAL-Python")
    for name in ("SEAL", "SEAL-Python"):  # see patches/README.md
        for patch in sorted((ROOT / "patches" / name).glob("*.patch")):
            run("git", "-C", SRC / name, "apply", "--verbose", patch)

    # Same options as the seal-python package: no compression library and no Microsoft GSL, so that the extension
    # needs nothing but the C++ runtime. SEAL sets no machine-specific flags, so the wheels run on any processor of
    # their architecture.
    options = ["-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_INSTALL_PREFIX={prefix}", "-DCMAKE_INSTALL_LIBDIR=lib",
               "-DCMAKE_POSITION_INDEPENDENT_CODE=ON", "-DBUILD_SHARED_LIBS=OFF", "-DSEAL_BUILD_DEPS=OFF",
               "-DSEAL_USE_MSGSL=OFF", "-DSEAL_USE_ZLIB=OFF", "-DSEAL_USE_ZSTD=OFF"]
    if sys.platform == "darwin":
        arch = os.environ.get("SEAL_ARCH")
        if arch:
            options.append(f"-DCMAKE_OSX_ARCHITECTURES={arch}")
    build = SRC / "SEAL-build"
    run("cmake", "-S", SRC / "SEAL", "-B", build, *options)
    run("cmake", "--build", build, "--config", "Release", "--parallel", os.cpu_count() or 2)
    run("cmake", "--install", build, "--config", "Release")
    print(f"SEAL {pins['SEAL_TAG']} installed in {prefix}")


if __name__ == "__main__":
    main()
