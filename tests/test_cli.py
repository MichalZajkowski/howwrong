"""Small readers of the command line. The self-check found that no test looked at their numbers."""
import argparse

import pytest

from howwrong.cli import _seconds, _share


@pytest.mark.parametrize(("text", "expected"), [("90s", 90), ("90", 90), ("1.5 m", 90), (" 2h ", 7200), ("0s", 0)])
def test_times(text, expected):
    assert _seconds(text) == expected


@pytest.mark.parametrize(("text", "expected"), [("10%", 0.1), ("0.1 %", 0.001), ("150%", 1.5)])
def test_shares(text, expected):
    assert _share(text) == pytest.approx(expected, rel=1e-12)


@pytest.mark.parametrize(("read", "text"), [(_seconds, "soon"), (_seconds, "-5s"), (_share, "10"), (_share, "ten%")])
def test_anything_else_is_refused(read, text):
    with pytest.raises(argparse.ArgumentTypeError, match="is not a"):
        read(text)
