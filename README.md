# Interpolist

`Interpolist` is a Python list you can read at fractional indices. Each list
element is a sample at an integer position. An index like `1.5` evaluates the
interpolation halfway between samples 1 and 2, and a slice like `a[::0.5]`
resamples the list at half-unit intervals.

Use it to resample regularly spaced measurements, draw a curve through
discrete data, or calculate intermediate values for an animation.

## Install

From the repository root, run `python -m pip install .`. Interpolist requires
Python 3.9 or later and has no runtime dependencies.

## Use

```python
from interpolist import Interpolist

a = Interpolist([0, 10, 20, 30], interpolation="linear")

assert a[1.5] == 15
assert a[-2.5] == 15
assert a[::0.5] == [0, 5, 10, 15, 20, 25, 30]
assert a[::-0.5] == [30, 25, 20, 15, 10, 5, 0]
assert a[0:3:1.0] == [0, 10, 20]
```

- Integer indices, including whole-valued floats such as `2.0`, return the
  stored object. Negative indices are relative to the list length, as in
  Python's built-in list.
- For a list of length `n`, a single index must lie in `[-n, n)`.
  Positions from `n - 1` up to `n` return the last element. An out-of-range
  index or a single index into an empty list raises `IndexError`.
- Slices with integer or omitted arguments follow Python's usual
  stop-exclusive rules. A slice with fractional arguments samples within
  the first and last stored positions, in the direction of the step. With a
  fractional step, the stop is included if the sampling grid reaches it.
  With an integer step, an explicit stop within the sample range is excluded.
- Slices return a plain `list`. Assignment and other list operations follow
  the rules of the built-in list.

## Interpolation modes

Select a mode at construction or with `a.set_interpolation("floor")`.

| Mode | Value at a fractional index |
| --- | --- |
| `floor` | Sample at the lower integer index |
| `round` | Nearest sample, with ties going to the higher index |
| `ceil` | Sample at the higher integer index |
| `linear` | Linear interpolation between the two neighboring samples |
| `cubic` (default) | Four-point Catmull–Rom interpolation, repeating the endpoint when a neighbor is missing |

The dots in both figures mark the stored samples. The cubic curve can
overshoot the values of the samples it connects. The linear and cubic modes
require values that support their arithmetic.

![Linear and cubic interpolation through five samples](docs/figures/continuous-interpolation.png)

The three stepwise modes select existing samples and work with arbitrary
Python objects.

![Floor, nearest-neighbor and ceiling interpolation through the same five samples](docs/figures/discrete-interpolation.png)

## Examples

After installing Interpolist, run any of these scripts with Python from the
repository root. They use sample data and write their results to standard output.

| Script | Application |
| --- | --- |
| [`align_temperature_readings.py`](examples/align_temperature_readings.py) | Compare two loggers that sample at the same rate but start five seconds apart. |
| [`thermistor_calibration.py`](examples/thermistor_calibration.py) | Estimate a temperature between two entries in a calibration table. |
| [`animation_frames.py`](examples/animation_frames.py) | Export positions at 24 frames per second from keyframes spaced half a second apart. |

To save the animation output, run `python examples/animation_frames.py > frames.csv`.

## Develop

```sh
python -m pip install -e ".[test,figures]"
python -m pytest
python scripts/generate_figures.py
```

The figure script uses Matplotlib and writes both PNGs to `docs/figures/`.

## License

[MIT](LICENSE)
