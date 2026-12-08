"""Compare two temperature loggers whose sampling times differ by 5 seconds."""

from interpolist import Interpolist


def main() -> None:
    """Estimate the reference temperature at each offset reading."""
    interval_s = 10
    offset_s = 5

    # Example readings from a short warm-up, in degrees Celsius.
    reference = Interpolist(
        [19.8, 20.1, 20.5, 20.9, 21.2, 21.4], interpolation="linear"
    )
    second_logger = [20.1, 20.4, 20.8, 21.1, 21.4]

    # This slice starts halfway between reference samples and keeps the 10 s cadence.
    start = offset_s / interval_s
    aligned_reference = reference[start : start + len(second_logger)]
    if len(aligned_reference) != len(second_logger):
        raise ValueError("Reference readings do not cover the second logger's time range")

    print("Time (s)  Reference (°C)  Second logger (°C)  Difference (°C)")
    for i, (expected, observed) in enumerate(zip(aligned_reference, second_logger)):
        time_s = offset_s + i * interval_s
        print(
            f"{time_s:8d}  {expected:14.2f}  {observed:18.2f}  {observed - expected:+15.2f}"
        )


if __name__ == "__main__":
    main()
