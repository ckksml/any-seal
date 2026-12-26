"""The Microsoft SEAL Python bindings (SEAL-Python), built as portable wheels for ckksml.

The API is that of the ``seal-python`` package: ``import ckksml_seal as seal`` works wherever ``import seal`` does.
The module has its own name so that it can be installed next to ``seal-python`` without conflict, but one process
can import only one of the two: both register the same C++ types.
"""

from importlib.metadata import version as _version

from .seal import *  # noqa: F403

#: the version of Microsoft SEAL, with a .postN suffix for rebuilds of the same release
__version__ = _version("ckksml-seal")
