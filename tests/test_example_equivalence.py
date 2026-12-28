"""Temporary before/after comparison of the Altair documentation examples."""

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

_EXAMPLES = Path(__file__).resolve().parents[1] / "scripts" / "examples"
_ORIGINALS = json.loads(
    Path(__file__).with_name("example_sources_before.json").read_text()
)

_RUNNER = """
import json
import random
import sys

import numpy as np

random.seed(42)
default_rng = np.random.default_rng
np.random.default_rng = lambda seed=None: default_rng(42 if seed is None else seed)

namespace = {}
exec(compile(sys.argv[1], "<example>", "exec"), namespace)
print(json.dumps(namespace["chart"].to_dict(), sort_keys=True))
"""


def _specification(source: str) -> dict[str, Any]:
    result = subprocess.run(
        [sys.executable, "-c", _RUNNER, source],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout.splitlines()[-1])


@pytest.mark.parametrize("filename", sorted(_ORIGINALS))
def test_example_equivalence(filename: str) -> None:
    assert _specification(_ORIGINALS[filename]) == _specification(
        (_EXAMPLES / filename).read_text()
    )
