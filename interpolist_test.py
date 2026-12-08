"""Regression tests for fractional indexing and list compatibility."""

from itertools import product

import pytest

from interpolist import InterpolationMode, Interpolist


@pytest.fixture(params=["floor", "round", "ceil", "linear", "cubic"])
def interpolated(request: pytest.FixtureRequest) -> Interpolist[object]:
    """Exercise the same samples in every interpolation mode."""
    return Interpolist([0, 10, 20, 30], interpolation=request.param)


@pytest.fixture
def linear() -> Interpolist[int]:
    """Provide samples whose interpolated values are easy to calculate."""
    return Interpolist([0, 10, 20, 30], interpolation="linear")


def test_all_integer_indexes_with_exact_points(interpolated: Interpolist[object]) -> None:
    """Float indexing with exact points is equivalent to integer indexing"""
    items = list(interpolated)
    for index in range(len(items)+1, -len(items)-3, -1):
        findex = float(index)
        try:
            result_int = items[index]
        except IndexError:
            with pytest.raises(IndexError):
                interpolated[findex]
        else:
            result_float = interpolated[findex]
            assert result_int == result_float, (index, result_int, result_float)
            assert type(result_float) is type(result_int)


def test_all_float_slices_with_exact_points(interpolated: Interpolist[object]) -> None:
    """Float slicing with exact points is equivalent to integer slicing"""
    items = list(interpolated)
    args = list(range(2*len(items), -2*len(items), -1)) + [None]
    for (start, stop, step) in product(args, args, args):
        fstart, fstop, fstep = (
            None if bound is None else float(bound) for bound in (start, stop, step)
        )
        try:
            result_int = items[start:stop:step]
        except ValueError:
            with pytest.raises(ValueError):
                interpolated[fstart:fstop:fstep]
        else:
            result_float = interpolated[fstart:fstop:fstep]
            assert result_int == result_float, ((start, stop, step), result_int, result_float)


def test_float_indexing_midpoints(linear: Interpolist[int]) -> None:
    """Test interpolation at midpoints between values"""
    with pytest.raises(IndexError): linear[-4.5]  # Out of bounds
    assert linear[-3.5] == 5   # Halfway between 0 and 10
    assert linear[-2.5] == 15  # Halfway between 10 and 20
    assert linear[-1.5] == 25  # Halfway between 20 and 30
    assert linear[-0.5] == 30  # Clamped to the last value
    assert linear[0.5] == 5   # Halfway between 0 and 10
    assert linear[1.5] == 15  # Halfway between 10 and 20
    assert linear[2.5] == 25  # Halfway between 20 and 30
    assert linear[3.5] == 30  # Clamped to the last value
    with pytest.raises(IndexError): linear[4.5]  # Out of bounds


def test_linear_edge_cases() -> None:
    """Test lists with less than three elements"""
    a0: Interpolist[int] = Interpolist([], interpolation="linear")
    with pytest.raises(IndexError): a0[0.5]

    a1 = Interpolist([42], interpolation="linear")
    with pytest.raises(IndexError): a1[-1.5]  # Out of bounds
    assert a1[-0.5] == 42  # Should return the only element
    assert a1[0.5] == 42  # Should return the only element
    with pytest.raises(IndexError): a1[1.5]  # Out of bounds

    a2 = Interpolist([0, 10], interpolation="linear")
    with pytest.raises(IndexError): a2[-2.5]  # Out of bounds
    assert a2[-1.5] == 5  # Halfway between 0 and 10
    assert a2[-0.5] == 10  # Clamped to the last value
    assert a2[0.5] == 5  # Halfway between 0 and 10
    assert a2[1.5] == 10  # Clamped to the last value
    with pytest.raises(IndexError): a2[2.5]  # Out of bounds


def test_cubic_edge_cases() -> None:
    """Check cubic interpolation when there are fewer than four samples."""
    a0: Interpolist[int] = Interpolist([], interpolation="cubic")
    with pytest.raises(IndexError): a0[0.5]

    a1 = Interpolist([42], interpolation="cubic")
    with pytest.raises(IndexError): a1[-1.5]  # Out of bounds
    assert a1[-0.5] == 42  # Should return the only element
    assert a1[0.5] == 42  # Should return the only element
    with pytest.raises(IndexError): a1[1.5]  # Out of bounds

    a2 = Interpolist([0, 10], interpolation="cubic")
    with pytest.raises(IndexError): a2[-2.5]  # Out of bounds
    assert a2[0.25] == 2.03125  # Distinguishes the cubic from a straight line
    assert a2[-1.5] == 5  # Halfway between 0 and 10
    assert a2[-0.5] == 10  # Clamped to the last value
    assert a2[0.5] == 5  # Halfway between 0 and 10
    assert a2[1.5] == 10  # Clamped to the last value
    with pytest.raises(IndexError): a2[2.5]  # Out of bounds


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        ("floor", [0, 0, 0]),
        ("round", [0, 10, 10]),
        ("ceil", [10, 10, 10]),
    ],
)
def test_discrete_interpolation(mode: InterpolationMode, expected: list[int]) -> None:
    """Check which neighbor each mode picks on either side of the midpoint."""
    a = Interpolist([0, 10])
    a.set_interpolation(mode)
    assert a[0.25:0.75:0.25] == expected


def test_fractional_slices(linear: Interpolist[int]) -> None:
    """Check clipping and endpoint inclusion in both directions."""
    expected = [0, 5, 10, 15, 20, 25, 30]
    assert linear[0:3:0.5] == expected
    assert linear[3::-0.5] == expected[::-1]
    assert linear[3:0:-0.5] == expected[::-1]
    assert linear[-10:10:0.5] == expected
    assert linear[10:-10:-0.5] == expected[::-1]
    assert linear[-4:-1:0.5] == expected
    assert linear[3:-1:-0.5] == [30]
    assert linear[0:3:0.75] == [0, 7.5, 15, 22.5, 30]
    assert linear[0:3:0.875] == [0, 8.75, 17.5, 26.25]
    assert linear[2.7:2.9:0.1] == pytest.approx([27, 28, 29])
    assert linear[2.9:2.7:-0.1] == pytest.approx([29, 28, 27])
    assert linear[0.3:0:-0.1] == pytest.approx([3, 2, 1, 0])
    assert linear[5:7:0.5] == []
    assert linear[0:3:-0.5] == []
    assert Interpolist()[::0.5] == []
    assert Interpolist([42])[::-0.5] == [42]


def test_fractional_bounds_with_integer_step(linear: Interpolist[int]) -> None:
    """Keep the stop exclusive when only the bounds are fractional."""
    assert linear[0.5:2.5] == [5, 15]
    assert linear[2.5:0.5:-1.0] == [25, 15]
    assert linear[0.5::1.0] == [5, 15, 25]
    assert linear[0:3:1.0] == [0, 10, 20]


def test_exact_points_return_stored_items(interpolated: Interpolist[object]) -> None:
    """Preserve object identity even when a coordinate is written as a float."""
    item = object()
    interpolated[1] = item
    assert interpolated[1.0] is item
    assert interpolated[-3.0] is item
    assert interpolated[1:1:0.5][0] is item


if __name__ == "__main__":
    pytest.main([__file__])
