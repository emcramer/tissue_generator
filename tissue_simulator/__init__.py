"""Deprecated alias for :mod:`tissue_generator`.

The package was renamed from ``tissue_simulator`` to ``tissue_generator``.
``import tissue_simulator`` and ``import tissue_simulator.<module>`` still work
and return the very same module objects as the new names, so isinstance
checks and pickles written under the old name keep working. New code should
import ``tissue_generator``.
"""

import importlib
import importlib.abc
import importlib.util
import sys
import warnings

_OLD = "tissue_simulator"
_NEW = "tissue_generator"

warnings.warn(
    "tissue_simulator has been renamed tissue_generator; "
    "import tissue_generator instead. The old name will be removed in a future release.",
    DeprecationWarning,
    stacklevel=2,
)


class _AliasLoader(importlib.abc.Loader):
    """Return the already-imported module under the new name."""

    def __init__(self, target):
        self._target = target
        self._spec = None

    def create_module(self, spec):
        module = importlib.import_module(self._target)
        self._spec = module.__spec__
        return module

    def exec_module(self, module):
        # The import system replaced __spec__ with the alias spec; restore it
        # so the module keeps describing itself by its real name.
        module.__spec__ = self._spec


class _AliasFinder(importlib.abc.MetaPathFinder):
    """Map ``tissue_simulator.X`` to ``tissue_generator.X``."""

    def find_spec(self, fullname, path=None, target=None):
        if not fullname.startswith(_OLD + "."):
            return None
        return importlib.util.spec_from_loader(fullname, _AliasLoader(_NEW + fullname[len(_OLD):]))


if not any(isinstance(f, _AliasFinder) for f in sys.meta_path):
    sys.meta_path.insert(0, _AliasFinder())

# The import system returns whatever sys.modules holds for this name once
# this file finishes, so ``import tissue_simulator`` yields tissue_generator.
sys.modules[_OLD] = importlib.import_module(_NEW)
