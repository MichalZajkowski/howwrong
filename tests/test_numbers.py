from collections import namedtuple
from dataclasses import dataclass

import numpy as np
import pytest

from howwrong.numbers import difference, is_numerical, sample, scaled

Fit = namedtuple("Fit", "slope count")


@dataclass(frozen=True)
class Comfort:
    temperature: float
    label: str
    parts: tuple


@dataclass(frozen=True, slots=True)
class Small:
    value: float


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (2.0, 3.0),
        (7, 7),
        (True, True),
        ("text", "text"),
        (None, None),
        (2 + 4j, 3 + 6j),
        ([2.0, 5, "a"], [3.0, 5, "a"]),
        ((2.0, (4.0,)), (3.0, (6.0,))),
        ({"a": 2.0, "n": 3}, {"a": 3.0, "n": 3}),
        (Fit(2.0, 9), Fit(3.0, 9)),
    ],
)
def test_real_numbers_are_scaled_and_everything_else_is_kept(value, expected):
    result = scaled(value, 1.5)
    assert result == expected
    assert type(result) is type(value)


@pytest.mark.parametrize("dtype", ["float32", "float64", "complex128"])
def test_arrays_keep_their_type_and_the_original(dtype):
    value = np.array([[1, 2], [4, 8]], dtype=dtype)
    result = scaled(value, 1.5)
    assert result.dtype == value.dtype
    np.testing.assert_array_equal(result, [[1.5, 3], [6, 12]])
    np.testing.assert_array_equal(value, [[1, 2], [4, 8]])


def test_results_with_named_fields():
    value = Comfort(20.0, "warm", (2.0, 3))
    result = scaled(value, 1.5)
    assert result == Comfort(30.0, "warm", (3.0, 3)) and type(result) is Comfort
    assert value == Comfort(20.0, "warm", (2.0, 3))
    assert scaled(Small(2.0), 1.5) == Small(3.0)
    assert scaled(Comfort, 1.5) is Comfort
    assert is_numerical(sample(value))
    assert difference(sample(value), sample(result)) == pytest.approx(0.5)
    assert difference(sample(value), sample(Comfort(20.0, "cold", (2.0, 3)))) is None


def test_integer_and_masked_arrays():
    assert scaled(np.array([1, 2]), 1.5).tolist() == [1, 2]
    masked = scaled(np.ma.masked_array([2.0, 4.0], mask=[False, True]), 1.5)
    assert masked.mask.tolist() == [False, True] and masked[0] == 3.0


def test_numpy_scalars():
    result = scaled(np.float32(2), 1.5)
    assert result == 3 and isinstance(result, np.float32)


def test_tables():
    pd = pytest.importorskip("pandas")
    table = pd.DataFrame({"t": [2.0, 4.0], "n": [1, 2], "id": ["a", "b"]}, index=[5, 6])
    expected = pd.DataFrame({"t": [3.0, 6.0], "n": [1, 2], "id": ["a", "b"]}, index=[5, 6])
    pd.testing.assert_frame_equal(scaled(table, 1.5), expected)
    pd.testing.assert_series_equal(scaled(table["t"], 1.5), expected["t"])


def test_tables_that_mix_text_and_numbers():
    pd = pytest.importorskip("pandas")
    right = pd.Series(["anosim", 5, 2.0, np.float64(0.5)], index=["method", "groups", "statistic", "p"], name="out")
    wrong = scaled(right, 1.5)
    pd.testing.assert_series_equal(wrong, pd.Series(["anosim", 5, 3.0, np.float64(0.75)], index=right.index, name="out"))
    assert right["statistic"] == 2.0 and is_numerical(sample(right))
    assert difference(sample(right), sample(wrong)) > 0
    table = scaled(pd.DataFrame({"mixed": ["x", 2.0], "n": [1, 2]}), 1.5)
    assert table["mixed"].tolist() == ["x", 3.0] and table["n"].tolist() == [1, 2]


def test_a_named_tuple_with_its_own_constructor():
    class Result(namedtuple("Result", "statistic p")):  # like the results of scipy.stats
        def __new__(cls, statistic, p, *, df):
            out = super().__new__(cls, statistic, p)
            out.df = df
            return out

    wrong = scaled(Result(2.0, 0.5, df=4.0), 1.5)
    assert type(wrong) is Result and wrong == (3.0, 0.75) and wrong.df == 6.0


def test_labelled_arrays_keep_labels_and_attributes():
    xr = pytest.importorskip("xarray")
    data = xr.DataArray([2.0, 4.0], dims="time", attrs={"units": "K"})
    result = scaled(data, 1.5)
    assert result.values.tolist() == [3.0, 6.0] and result.attrs == {"units": "K"} and result.dims == ("time",)
    both = scaled(xr.Dataset({"a": data, "n": ("time", [1, 2])}), 1.5)
    assert both["a"].values.tolist() == [3.0, 6.0] and both["n"].values.tolist() == [1, 2]


def test_a_summary_tells_real_numbers_from_counts():
    assert is_numerical(sample(2.5)) and is_numerical(sample(np.array([0.0, 1.5])))
    assert not is_numerical(sample(3)) and not is_numerical(sample("2.5")) and not is_numerical(sample(0.0))
    assert not is_numerical(sample(float("nan")))


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        (4.0, 4.0, 0.0),
        (4.0, 5.0, 0.25),
        ([1.0, 10.0], [2.0, 10.0], 0.1),  # one unit, compared with the largest value
        (float("nan"), float("nan"), 0.0),
        (4.0, float("nan"), None),
        (0.0, 3.0, None),
        ([1.0], [1.0, 2.0], None),
        ("a", "b", None),
    ],
)
def test_size_of_a_change(old, new, expected):
    assert difference(sample(old), sample(new)) == expected


def test_a_change_outside_the_sampled_values_is_still_seen():
    old = np.ones(1000)
    new = old.copy()
    new[-1] = 5.0
    assert difference(sample(old), sample(new)) is None
    assert difference(sample(old), sample(old.copy())) == 0.0


def test_an_unreadable_result_does_not_break_the_run():
    class Strange:
        def __getattr__(self, name):
            raise RuntimeError(name)

    assert sample(Strange())["n"] == []
