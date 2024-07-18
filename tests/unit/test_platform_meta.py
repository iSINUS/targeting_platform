"""Tests for `platform_meta` module."""

from typing import Any, List, Tuple
from targeting_platform import PlatformMeta as Platform
import pytest

from targeting_platform.platform import LocationFormats


@pytest.mark.parametrize(  # type: ignore
    "periods,expected",
    [
        ([], []),
        ([("MONDAY", (0, 10))], [{"start_minute": 0, "end_minute": 600, "days": [1], "timezone_type": "ADVERTISER"}]),
        (
            [("MONDAY", (0, 10)), ("MONDAY", (11, 20)), ("FRIDAY", (11, 11)), ("SUNDAY", (-4, 28)), ("SUNDAY", (-4, -40)), ("DAY", (-4, 28))],
            [
                {"start_minute": 0, "end_minute": 600, "days": [1], "timezone_type": "ADVERTISER"},
                {"start_minute": 660, "end_minute": 1200, "days": [1], "timezone_type": "ADVERTISER"},
                {"start_minute": 0, "end_minute": 1440, "days": [0], "timezone_type": "ADVERTISER"},
            ],
        ),
        (
            [("MONDAY", (0, 10)), ("SUNDAY", (0, 10))],
            [
                {"start_minute": 0, "end_minute": 600, "days": [1, 0], "timezone_type": "ADVERTISER"},
            ],
        ),
    ],
)
def test_to_format_periods(periods: List[Tuple[str, Tuple[int, int]]], expected: List[Any]) -> None:
    assert Platform.to_format_periods(periods) == expected


@pytest.mark.parametrize(  # type: ignore
    "periods,expected",
    [
        ([], []),
        ([{"start_minute": 0, "end_minute": 600, "days": [1]}], [("MONDAY", (0, 10))]),
        (
            [
                {"start_minute": 0, "end_minute": 600, "days": [1]},
                {"start_minute": 660, "end_minute": 1200, "days": [1]},
                {"start_minute": 0, "end_minute": 1440, "days": [0]},
            ],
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
                {"latitude": 55.20083530315013, "longitude": 30.2269637437, "radius": 1.301, "distance_unit": "kilometer"},
                {"latitude": 55.20083530315013, "longitude": 30.226963743700008, "radius": 0.186, "distance_unit": "kilometer"},
                {"latitude": 42.54696991104732, "longitude": -93.77571343936751, "radius": 1.404, "distance_unit": "kilometer"},
            ],
        ),
        (
            [(-91, 1233, 123), (-55, 1233, 123), (-1, -1, 200000), (55.200835, 30.226964, 1.301), (42.546970, -93.775713, 1.404)],
            LocationFormats.lat_lng,
            [
                {"latitude": -1, "longitude": -1, "radius": 80, "distance_unit": "kilometer"},
                {"latitude": 55.200835, "longitude": 30.226964, "radius": 1.301, "distance_unit": "kilometer"},
                {"latitude": 42.54697, "longitude": -93.775713, "radius": 1.404, "distance_unit": "kilometer"},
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
                {"latitude": 55.20083530315013, "longitude": 30.2269637437, "radius": 1.301, "distance_unit": "kilometer"},
                {"latitude": 55.20083530315013, "longitude": 30.226963743700008, "radius": 0.186, "distance_unit": "kilometer"},
                {"latitude": 42.54696991104732, "longitude": -93.77571343936751, "radius": 1.404, "distance_unit": "kilometer"},
                {"latitude": 42.54696991104732, "longitude": -93.77571343936751, "radius": 1.404, "distance_unit": "mile"},
            ],
            LocationFormats.h3,
            ["871f6b265ffffff", "891f6b26503ffff", "87262bc6bffffff", "86262bc6fffffff"],
        ),
        (
            [
                {"latitude": 55.200835, "longitude": 30.226964, "radius": 1.301, "distance_unit": "kilometer"},
                {"latitude": 42.54697, "longitude": -93.775713, "radius": 1.404, "distance_unit": "kilometer"},
            ],
            LocationFormats.lat_lng,
            [(55.200835, 30.226964, 1.301), (42.546970, -93.775713, 1.404)],
        ),
    ],
)
def test_from_format_locations(locations: List[Any], format: LocationFormats, expected: List[str] | List[Tuple[float, float, float]]) -> None:
    assert Platform.from_format_locations(locations, format) == expected
