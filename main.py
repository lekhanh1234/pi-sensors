import os
import sys
import time

import adafruit_dht
import board


def get_gpio_pin_from_env() -> int:
    env_value = os.getenv("GPIO_PIN", "4")
    try:
        return int(env_value)
    except ValueError:
        print(f"Invalid GPIO_PIN value '{env_value}', defaulting to 4", file=sys.stderr)
        return 4


def get_poll_interval_from_env() -> float:
    env_value = os.getenv("POLL_INTERVAL", "2.0")
    try:
        interval = float(env_value)
        return interval if interval > 0 else 2.0
    except ValueError:
        return 2.0


def resolve_digitalio_pin(pin_number: int):
    # Map simple BCM pin numbers to board pins provided by Blinka
    # Common default for DHT22 on Pi is GPIO4
    mapping = {
        2: board.D2,
        3: board.D3,
        4: board.D4,
        5: board.D5,
        6: board.D6,
        7: board.D7,
        8: board.D8,
        9: board.D9,
        10: board.D10,
        11: board.D11,
        12: board.D12,
        13: board.D13,
        14: board.D14,
        15: board.D15,
        16: board.D16,
        17: board.D17,
        18: board.D18,
        19: board.D19,
        20: board.D20,
        21: board.D21,
        22: board.D22,
        23: board.D23,
        24: board.D24,
        25: board.D25,
        26: board.D26,
        27: board.D27,
    }
    if pin_number not in mapping:
        raise ValueError(f"Unsupported GPIO pin: {pin_number}")
    return mapping[pin_number]


def main() -> None:
    gpio_pin_num = get_gpio_pin_from_env()
    poll_interval = get_poll_interval_from_env()

    try:
        digital_pin = resolve_digitalio_pin(gpio_pin_num)
    except Exception as exc:
        print(f"Failed to resolve GPIO pin {gpio_pin_num}: {exc}", file=sys.stderr)
        sys.exit(1)

    dht_device = adafruit_dht.DHT22(digital_pin, use_pulseio=False)

    print(
        f"Starting DHT22 reader on GPIO{gpio_pin_num} with interval {poll_interval:.2f}s",
        flush=True,
    )

    while True:
        try:
            temperature_c = dht_device.temperature
            humidity = dht_device.humidity

            # The sensor can return None on transient read errors
            if temperature_c is None or humidity is None:
                raise RuntimeError("Sensor read returned None")

            print(
                f"temperature_c={temperature_c:.2f} humidity_percent={humidity:.2f}",
                flush=True,
            )
        except RuntimeError as error:
            # DHT sensors are somewhat temperamental; brief errors are expected.
            print(f"read_error={error}", file=sys.stderr, flush=True)
        except Exception as error:
            print(f"fatal_error={error}", file=sys.stderr, flush=True)
            try:
                dht_device.exit()
            finally:
                sys.exit(2)
        time.sleep(poll_interval)


if __name__ == "__main__":
    main()


