"""An operator that returns twice the right value passes the three checks in the test template of PyLops 2.9.0.

The skill `newop` asks an AI agent for "a forward check against an independently computed expected result
(e.g. `Op.todense() @ x`, or the original source implementation's output)". Its template for the tests,
`.claude/skills/newop/reference/test_template.py`, has a dot test, a comparison with `Op.todense() @ x` and an
inversion. Unless an operator brings its own `todense`, this method applies the same operator to the identity
matrix, so the comparison is one of the operator with itself. The limits below are those of the template.

    python -m pip install pylops==2.9.0
    python pylops_checks.py
"""
import numpy as np
import pylops
from numpy.testing import assert_array_almost_equal
from pylops.optimization.basic import lsqr
from pylops.utils import dottest


class Doubled(pylops.CausalIntegration):
    """The running sum of a signal, but twice as large, forward and adjoint."""

    def _matvec(self, x):
        return 2 * super()._matvec(x)

    def _rmatvec(self, x):
        return 2 * super()._rmatvec(x)


def passes(check, *args, **kwargs):
    try:
        check(*args, **kwargs)
    except AssertionError:
        return "FAILS"
    return "passes"


n = 11
x = np.ones(n)
print("PyLops", pylops.__version__)
for name, kind in (("the released operator", pylops.CausalIntegration), ("twice the right value", Doubled)):
    op = kind(n, kind="full")
    y = op * x
    print(f"\n{name}")
    print("  dot test                    ", "passes" if dottest(op, n, n, rtol=1e-6) else "FAILS")
    print("  Op.todense() @ x            ", passes(assert_array_almost_equal, y, op.todense() @ x, decimal=6))
    print("  inversion                   ", passes(assert_array_almost_equal, x, lsqr(op, y, x0=np.zeros_like(x), niter=300, show=0)[0], decimal=4))
    print("  running sum from NumPy      ", passes(assert_array_almost_equal, y, np.cumsum(x), decimal=6))
