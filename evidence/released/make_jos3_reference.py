"""The reference file of test_jos3_class is missing in the source archive on PyPI. This writes it again from the released code, with the same steps as the test.

Usage: python make_jos3_reference.py <folder of the unpacked source archive>
"""
import re, sys
from pathlib import Path
root = Path(sys.argv[1]); test = (root / "tests/test_jos3.py").read_text()
body = test[test.index("def test_jos3_class"):]; steps = body[body.index("\n") + 1:body.index("    # Results to compare")]
import textwrap
space = {}
exec("import numpy as np\nfrom pythermalcomfort.models import JOS3\n" + textwrap.dedent(steps), space)
values = space["dict_output"]["t_skin_mean"]
file = root / "examples/jos3_output_example/jos3_example1 (default output).csv"; file.parent.mkdir(parents=True, exist_ok=True)
file.write_text("rebuilt from the released code\n\nmean skin temperature\n" + "\n".join(repr(float(v)) for v in values) + "\n"); print(len(values), "values", values[:2], values[-1:])
