# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Current-delta short-call auction. All equilibria in increasing order."""
import ctypes
from functools import cache
from pathlib import Path
import subprocess
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent


@cache
def _solver():
    tmp = tempfile.TemporaryDirectory(prefix="short-call-equilibria-")
    library = Path(tmp.name) / "roots.so"
    subprocess.run(["c++", "-std=c++17", "-O3", "-fPIC", "-shared", "-ffp-contract=off",
                    str(HERE / "roots.cpp"), "-o", str(library)], check=True)
    fn = ctypes.CDLL(str(library)).roots_batch
    doubles = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
    ints = np.ctypeslib.ndpointer(np.int32, flags="C_CONTIGUOUS")
    fn.argtypes = [ctypes.c_int, ctypes.c_double, doubles, doubles, doubles,
                   doubles, ints, ints, doubles]
    fn.restype = ctypes.c_int
    return fn, tmp


def enumerate_roots(a, b, m, w):
    b, m, w = (np.ascontiguousarray(x, dtype=np.float64) for x in (b, m, w))
    if b.ndim != 1 or m.shape != b.shape or w.shape != b.shape:
        raise ValueError("Expected equally sized vectors of auction states")
    roots = np.full((len(b), 3), np.nan)
    counts = np.empty(len(b), dtype=np.int32)
    stable = np.zeros((len(b), 3), dtype=np.int32)
    ratios = np.empty(len(b))
    fn, _ = _solver()
    status = fn(len(b), a, b, m, w, roots, counts, stable, ratios)
    if status:
        raise ArithmeticError(f"Invalid state or failed clearing, status {status}")
    return roots, counts, stable.astype(bool), ratios


def choose(roots, stable, without):
    """Ties go to the smaller move because the columns are increasing."""
    previous = np.nanargmin(np.abs(roots), axis=1)
    distances = np.where(stable, np.abs(roots - without[:, None]), np.inf)
    anchor = distances.argmin(axis=1)
    return previous, anchor
