import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(scope="session")
def vdir(tmp_path_factory):
    """Fresh vectors in a temp dir, so tests never depend on stale files."""
    from isp import gen
    d = tmp_path_factory.mktemp("vectors")
    for name in gen.SETS:
        gen.write_set(name, d)
    return d
