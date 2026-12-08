"""List indexing and slicing with interpolation."""

from collections.abc import Callable, Iterable
from decimal import Decimal
from fractions import Fraction
from math import ceil, ulp
from numbers import Real
from operator import index as integer_index
from typing import Any, Literal, SupportsIndex, TypeVar, Union, cast, overload

__all__ = ["InterpolationMode", "Interpolist"]

InterpolationMode = Literal["floor", "round", "ceil", "linear", "cubic"]
_FractionalIndex = Union[float, Fraction, Decimal]
_Index = Union[SupportsIndex, _FractionalIndex]
_Coordinate = Union[int, _FractionalIndex]
_T = TypeVar("_T")


def _normalize_index(index: _Index) -> _Coordinate:
    """Keep fractional coordinates and convert exact indices to integers."""
    try:
        return integer_index(cast(SupportsIndex, index))
    except TypeError:
        if not isinstance(index, (Real, Decimal)):
            raise TypeError("indices must be real numbers") from None
    try:
        integer = int(index)
    except (ValueError, OverflowError):
        raise ValueError("indices must be finite") from None
    return integer if index == integer else cast(_Coordinate, index)


class Interpolist(list[_T]):
    """A list that supports interpolated reads at fractional indices."""

    interpolation: Callable[[_Coordinate], Any]

    def __init__(
        self, *args: Iterable[_T], interpolation: InterpolationMode = "cubic"
    ) -> None:
        """Initialize the samples and select the interpolation mode."""
        super().__init__(*args)
        self.set_interpolation(interpolation)

    @overload
    def __getitem__(self, index: SupportsIndex) -> _T: ...

    @overload
    def __getitem__(self, index: slice) -> list[Any]: ...

    @overload
    def __getitem__(self, index: _FractionalIndex) -> Any: ...

    def __getitem__(self, index: Union[_Index, slice]) -> Any:
        """Read a sample or evaluate a slice of the interpolated list."""
        if isinstance(index, slice):
            return self._get_slice(index)
        return self._get_item(index)

    def _get_item(self, index: _Index) -> Any:
        """Resolve a single index before evaluating the interpolation."""
        # Whole-number indices use ordinary list lookup.
        position = _normalize_index(index)
        if isinstance(position, int):
            return super().__getitem__(position)

        # Check the fractional index and resolve negative offsets.
        length = len(self)
        if not -length <= position < length:
            raise IndexError("list index out of range")
        if position < 0:
            position += length
        return self._value_at(position)

    def _value_at(self, position: _Coordinate) -> Any:
        """Evaluate at a position already measured from the start of the list."""
        low = int(position)
        if position >= len(self) - 1:
            return super().__getitem__(-1)
        if position == low:
            return super().__getitem__(low)
        return self.interpolation(position)

    def _get_slice(self, index: slice) -> list[Any]:
        """Sample within the stored points in the direction of the step."""
        # Normalize the slice and delegate fully integral slices to list.
        # Mixed numeric operands follow the rules of their runtime types.
        step: Any = 1 if index.step is None else _normalize_index(index.step)
        if step == 0:
            raise ValueError("slice step cannot be zero")
        start: Any = None if index.start is None else _normalize_index(index.start)
        stop: Any = None if index.stop is None else _normalize_index(index.stop)
        if isinstance(step, int) and all(
            bound is None or isinstance(bound, int) for bound in (start, stop)
        ):
            return super().__getitem__(slice(start, stop, step))
        if not self:
            return []

        # Resolve the bounds and clip to the stored sample positions.
        length = len(self)
        first, last = (0, length - 1) if step > 0 else (length - 1, 0)
        if start is None:
            start = first
        elif start < 0:
            start += length
        if stop is None:
            stop = last
        elif stop < 0:
            stop += length
        if step > 0:
            start = max(start, first)
            end = min(stop, last)
            distance = end - start
        else:
            start = min(start, first)
            end = max(stop, last)
            distance = start - end
        # Decide whether the clipped endpoint is eligible for sampling.
        include_end = not isinstance(step, int) or index.stop is None or end != stop
        if distance < 0:
            return []
        if distance == 0:
            return [self._value_at(end)] if include_end else []

        # Count the samples before the endpoint and check whether the grid reaches it.
        steps = distance / abs(step)
        nearest = round(steps)
        if isinstance(steps, float):
            # Compare positions to allow for rounding when subtracting the bounds.
            position = start + nearest * step
            reaches_end = abs(position - end) <= 2 * max(ulp(start), ulp(end))
        else:
            reaches_end = steps == nearest
        reaches_end = reaches_end and nearest > 0
        count = nearest if reaches_end else max(1, ceil(steps))
        values = [self._value_at(start + i * step) for i in range(count)]
        if include_end and reaches_end:
            values.append(self._value_at(end))
        return values

    def set_interpolation(self, interpolation: InterpolationMode) -> None:
        """Select the mode used for subsequent fractional reads."""
        if interpolation == "floor":
            self.interpolation = lambda x: self[int(x)]
        elif interpolation == "round":
            self.interpolation = lambda x: self[
                min(int(x) + (x - int(x) >= 0.5), len(self) - 1)
            ]
        elif interpolation == "ceil":
            self.interpolation = lambda x: self[min(ceil(x), len(self) - 1)]
        elif interpolation == "linear":
            self.interpolation = self.linear_interpolation
        elif interpolation == "cubic":
            self.interpolation = self.cubic_interpolation
        else:
            raise ValueError(f"Unknown interpolation method: {interpolation}")

    def linear_interpolation(self, x: _Coordinate) -> Any:
        """Evaluate the line between the two neighbors at position x."""
        low = int(x)
        p0: Any = self[low]
        p1: Any = self[min(low + 1, len(self) - 1)]
        t = x - low
        return p0 * (1 - t) + p1 * t

    def cubic_interpolation(self, x: _Coordinate) -> Any:
        """Evaluate the four-point Catmull–Rom spline at position x."""
        low = int(x)
        p1: Any = self[low]
        if low == len(self) - 1:
            return p1

        # Repeat an endpoint whenever a neighboring sample is missing.
        p0: Any = self[max(low - 1, 0)]
        p2: Any = self[min(low + 1, len(self) - 1)]
        p3: Any = self[min(low + 2, len(self) - 1)]
        t = x - low

        # Evaluate the cubic in Horner form.
        tangent = -p0 + p2
        quadratic = 2 * p0 - 5 * p1 + 4 * p2 - p3
        cubic = -p0 + 3 * p1 - 3 * p2 + p3
        return p1 + t * (tangent + t * (quadratic + t * cubic)) / 2
