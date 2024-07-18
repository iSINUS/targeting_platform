"""Tests for `platform_ttd` module."""

from typing import Any, List, Tuple
from targeting_platform import PlatformTTD as Platform
import pytest

from targeting_platform.platform import LocationFormats


@pytest.mark.parametrize(  # type: ignore
    "periods,expected",
    [
        ([], []),
        ([("MONDAY", (0, 10))], [{"HourOfWeek": hour} for hour in range(24, 34)]),
        (
            [("MONDAY", (0, 10)), ("MONDAY", (11, 20)), ("FRIDAY", (11, 11)), ("SUNDAY", (-4, 28)), ("SUNDAY", (-4, -40)), ("DAY", (-4, 28))],
            [{"HourOfWeek": hour} for hour in range(24, 34)] + [{"HourOfWeek": hour} for hour in range(35, 44)] + [{"HourOfWeek": hour} for hour in range(0, 24)],
        ),
    ],
)
def test_to_format_periods(periods: List[Tuple[str, Tuple[int, int]]], expected: List[Any]) -> None:
    assert Platform.to_format_periods(periods) == expected


@pytest.mark.parametrize(  # type: ignore
    "periods,expected",
    [
        ([], []),
        ([{"HourOfWeek": hour} for hour in range(24, 34)], [("MONDAY", (0, 10))]),
        (
            [{"HourOfWeek": hour} for hour in range(24, 34)] + [{"HourOfWeek": hour} for hour in range(35, 44)] + [{"HourOfWeek": hour} for hour in range(0, 24)],
            [("MONDAY", (0, 10)), ("MONDAY", (11, 20)), ("SUNDAY", (0, 24))],
        ),
    ],
)
def test_from_format_periods(periods: List[Any], expected: List[Tuple[str, Tuple[int, int]]]) -> None:
    assert Platform.from_format_periods(periods) == expected


@pytest.mark.parametrize(  # type: ignore
    "locations,format,expected",
    [
        (
            ["871f6b265ffffff", "891f6b26503ffff", "87262bc6bffffff", "dfg"],
            LocationFormats.h3,
            [
                {"LatDeg": 55.20083530315013, "LngDeg": 30.2269637437, "RadMet": 1300},
                {"LatDeg": 55.20083530315013, "LngDeg": 30.226963743700008, "RadMet": 185},
                {"LatDeg": 42.54696991104732, "LngDeg": -93.77571343936751, "RadMet": 1404},
            ],
        ),
        (
            [(-91, 1233, 123), (-55, 1233, 123), (-1, -1, 200000), (55.200835, 30.226964, 1301), (42.546970, -93.775713, 1404)],
            LocationFormats.lat_lng,
            [
                {"LatDeg": -1, "LngDeg": -1, "RadMet": 100000},
                {"LatDeg": 55.200835, "LngDeg": 30.226964, "RadMet": 1301},
                {"LatDeg": 42.54697, "LngDeg": -93.775713, "RadMet": 1404},
            ],
        ),
    ],
)
def test_to_format_locations(locations: List[str] | List[Tuple[float, float, float]], format: LocationFormats, expected: List[Any]) -> None:
    assert Platform.to_format_locations(locations, format) == expected


@pytest.mark.parametrize(  # type: ignore
    "locations,format,expected",
    [
        (
            [
                {"LatDeg": 55.20083530315013, "LngDeg": 30.2269637437, "RadMet": 1300},
                {"LatDeg": 55.20083530315013, "LngDeg": 30.226963743700008, "RadMet": 185},
                {"LatDeg": 42.54696991104732, "LngDeg": -93.77571343936751, "RadMet": 1404},
            ],
            LocationFormats.h3,
            ["871f6b265ffffff", "891f6b26503ffff", "87262bc6bffffff"],
        ),
        (
            [
                {"LatDeg": 55.200835, "LngDeg": 30.226964, "RadMet": 1301},
                {"LatDeg": 42.54697, "LngDeg": -93.775713, "RadMet": 1404},
            ],
            LocationFormats.lat_lng,
            [(55.200835, 30.226964, 1.301), (42.546970, -93.775713, 1.404)],
        ),
    ],
)
def test_from_format_locations(locations: List[Any], format: LocationFormats, expected: List[str] | List[Tuple[float, float, float]]) -> None:
    assert Platform.from_format_locations(locations, format) == expected
