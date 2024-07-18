"""Tests for `platform_meta` module."""

from typing import Any, List, Tuple
from targeting_platform import PlatformDV360 as Platform
import pytest

from targeting_platform.platform import LocationFormats


@pytest.mark.parametrize(  # type: ignore
    "periods,expected",
    [
        ([], []),
        ([("MONDAY", (0, 1))], [{"dayAndTimeDetails": {"dayOfWeek": "MONDAY", "startHour": 0, "endHour": 1, "timeZoneResolution": "TIME_ZONE_RESOLUTION_ADVERTISER"}}]),
        (
            [("MONDAY", (0, 10)), ("MONDAY", (11, 20)), ("FRIDAY", (11, 11)), ("SUNDAY", (-4, 28)), ("SUNDAY", (-4, -40)), ("DAY", (-4, 28))],
            [
                {"dayAndTimeDetails": {"dayOfWeek": "MONDAY", "startHour": 0, "endHour": 10, "timeZoneResolution": "TIME_ZONE_RESOLUTION_ADVERTISER"}},
                {"dayAndTimeDetails": {"dayOfWeek": "MONDAY", "startHour": 11, "endHour": 20, "timeZoneResolution": "TIME_ZONE_RESOLUTION_ADVERTISER"}},
                {"dayAndTimeDetails": {"dayOfWeek": "SUNDAY", "startHour": 0, "endHour": 24, "timeZoneResolution": "TIME_ZONE_RESOLUTION_ADVERTISER"}},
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
        ([{"dayAndTimeDetails": {"dayOfWeek": "MONDAY", "startHour": 0, "endHour": 10}}], [("MONDAY", (0, 10))]),
        (
            [
                {"dayAndTimeDetails": {"dayOfWeek": "MONDAY", "endHour": 10}},
                {"dayAndTimeDetails": {"dayOfWeek": "MONDAY", "startHour": 11, "endHour": 20}},
                {"dayAndTimeDetails": {"dayOfWeek": "SUNDAY", "startHour": 0, "endHour": 24}},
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
                {"poiDetails": {"proximityRadiusAmount": 1.301, "proximityRadiusUnit": "DISTANCE_UNIT_KILOMETERS", "targetingOptionId": "55200835;30226964"}},
                {"poiDetails": {"proximityRadiusAmount": 0.186, "proximityRadiusUnit": "DISTANCE_UNIT_KILOMETERS", "targetingOptionId": "55200835;30226964"}},
                {"poiDetails": {"proximityRadiusAmount": 1.404, "proximityRadiusUnit": "DISTANCE_UNIT_KILOMETERS", "targetingOptionId": "42546970;-93775713"}},
            ],
        ),
        (
            [(-91, 1233, 123), (-55, 1233, 123), (-1, -1, 200000), (55.200835, 30.226964, 1.301), (42.546970, -93.775713, 1.404)],
            LocationFormats.lat_lng,
            [
                {"poiDetails": {"proximityRadiusAmount": 800, "proximityRadiusUnit": "DISTANCE_UNIT_KILOMETERS", "targetingOptionId": "-1000000;-1000000"}},
                {"poiDetails": {"proximityRadiusAmount": 1.301, "proximityRadiusUnit": "DISTANCE_UNIT_KILOMETERS", "targetingOptionId": "55200835;30226964"}},
                {"poiDetails": {"proximityRadiusAmount": 1.404, "proximityRadiusUnit": "DISTANCE_UNIT_KILOMETERS", "targetingOptionId": "42546970;-93775713"}},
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
                {"poiDetails": {"proximityRadiusAmount": 1.301, "proximityRadiusUnit": "DISTANCE_UNIT_KILOMETERS", "targetingOptionId": "55200835;30226964"}},
                {"poiDetails": {"proximityRadiusAmount": 0.186, "proximityRadiusUnit": "DISTANCE_UNIT_KILOMETERS", "targetingOptionId": "55200835;30226964"}},
                {"poiDetails": {"proximityRadiusAmount": 1.404, "proximityRadiusUnit": "DISTANCE_UNIT_KILOMETERS", "targetingOptionId": "42546970;-93775713"}},
                {"poiDetails": {"proximityRadiusAmount": 1.404, "proximityRadiusUnit": "DISTANCE_UNIT_MILES", "targetingOptionId": "42546970;-93775713"}},
            ],
            LocationFormats.h3,
            ["871f6b265ffffff", "891f6b26503ffff", "87262bc6bffffff", "86262bc6fffffff"],
        ),
        (
            [
                {"poiDetails": {"proximityRadiusAmount": 1.301, "proximityRadiusUnit": "DISTANCE_UNIT_KILOMETERS", "targetingOptionId": "55200835;30226964"}},
                {"poiDetails": {"proximityRadiusAmount": 1.404, "proximityRadiusUnit": "DISTANCE_UNIT_KILOMETERS", "targetingOptionId": "42546970;-93775713"}},
            ],
            LocationFormats.lat_lng,
            [(55.200835, 30.226964, 1.301), (42.546970, -93.775713, 1.404)],
        ),
    ],
)
def test_from_format_locations(locations: List[Any], format: LocationFormats, expected: List[str] | List[Tuple[float, float, float]]) -> None:
    assert Platform.from_format_locations(locations, format) == expected
