"""Convert an ADC reading to temperature using a thermistor calibration table."""

from interpolist import Interpolist

FIRST_CODE = 1600
CODE_STEP = 200
# Example calibration for equally spaced ADC codes from 1600 through 2400.
TEMPERATURES_C = Interpolist([35.5, 31.7, 28.0, 24.4, 20.8], interpolation="linear")


def temperature_at(adc_code: int) -> float:
    """Estimate the temperature in Celsius within the calibrated range."""
    last_code = FIRST_CODE + CODE_STEP * (len(TEMPERATURES_C) - 1)
    if not FIRST_CODE <= adc_code <= last_code:
        raise ValueError(f"ADC code must be between {FIRST_CODE} and {last_code}")

    position = (adc_code - FIRST_CODE) / CODE_STEP
    return TEMPERATURES_C[position]


def main() -> None:
    """Show lookups at calibration points and between them."""
    print("ADC code  Temperature (°C)")
    for adc_code in (1600, 1875, 2200, 2375, 2400):
        print(f"{adc_code:8d}  {temperature_at(adc_code):16.2f}")


if __name__ == "__main__":
    main()
