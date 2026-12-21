"""The pre-rename import name ``tissue_simulator`` still works."""

import pickle
import subprocess
import sys

import pytest


def _run(code):
    """Run code in a fresh interpreter, so module caching from other tests cannot hide a failure."""
    return subprocess.run([sys.executable, "-W", "error::DeprecationWarning", "-c", code],
                          capture_output=True, text=True)


def test_old_name_warns():
    result = _run("import tissue_simulator")
    assert result.returncode != 0 and "renamed tissue_generator" in result.stderr


def test_old_names_are_the_same_modules():
    with pytest.warns(DeprecationWarning):
        import tissue_simulator
    import tissue_generator
    import tissue_generator.density
    import tissue_simulator.density
    from tissue_simulator.packing import SpherePacker

    assert tissue_simulator is tissue_generator
    assert tissue_simulator.density is tissue_generator.density
    assert SpherePacker is tissue_generator.packing.SpherePacker
    assert tissue_generator.density.__spec__.name == "tissue_generator.density"


def test_pickle_written_under_old_name_loads():
    from tissue_generator.tissue import Cell

    data = pickle.dumps(Cell((1.0, 2.0, 3.0), 4.0, "A"), protocol=2)
    old = data.replace(b"tissue_generator.tissue", b"tissue_simulator.tissue")
    assert old != data
    code = (
        "import pickle, warnings; warnings.simplefilter('ignore');"
        f"c = pickle.loads({old!r});"
        "import tissue_generator.tissue as t; assert type(c) is t.Cell, type(c)"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
