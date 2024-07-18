"""Tests for `platform` module."""

from typing import Any, Dict, List
import pytest
from targeting_platform import Platform


@pytest.fixture(scope="session")  # type: ignore
def platform() -> Platform:
    """Create platform object.

    Returns
    -------
        Platform: platform object

    """
    platform = Platform(credentials={})
    return platform


@pytest.mark.parametrize(  # type: ignore
    "first_level_id,expected",
    [("any", True)],
)
def test_validate_credentials(platform: Platform, first_level_id: str, expected: bool) -> None:
    assert platform.validate_credentials(first_level_id) == expected


def test_get_locations_max(platform: Platform) -> None:
    assert platform.get_locations_max() == 10000


@pytest.mark.parametrize(  # type: ignore
    "first_level_id,second_level_ids,only_placements,no_placements,is_force_update,expected",
    [("db7oi9x", None, False, False, False, {})],
)
def test_get_catalog(
    platform: Platform,
    first_level_id: str,
    second_level_ids: List[str] | None,
    only_placements: bool,
    no_placements: bool,
    is_force_update: bool,
    expected: Dict[str, Any],
) -> None:
    assert (
        platform.get_catalog(
            first_level_id=first_level_id,
            second_level_ids=second_level_ids,
            only_placements=only_placements,
            no_placements=no_placements,
            is_force_update=is_force_update,
        )
        == expected
    )


@pytest.mark.parametrize(  # type: ignore
    "first_level_id,second_level_id,third_level_id,expected", [("db7oi9x", None, None, {"placements": []})]
)
def test_get_all_placements(
    platform: Platform,
    first_level_id: str,
    second_level_id: str | None,
    third_level_id: str | None,
    expected: Dict[str, Any],
) -> None:
    assert platform.get_all_placements(first_level_id=first_level_id, second_level_id=second_level_id, third_level_id=third_level_id) == expected


def test_get_placement(platform: Platform) -> None:
    assert platform.get_placement(first_level_id="", placement_id="") == {}


def test_duplicate_placement(platform: Platform) -> None:
    assert platform.duplicate_placement(first_level_id="", placement_id="", suffixes=[]) == []


def test_delete_placement(platform: Platform) -> None:
    assert platform.delete_placement(first_level_id="", placement_ids=[]) == []


def test_clear_placement(platform: Platform) -> None:
    assert platform.clear_placement(first_level_id="", placement_ids=[]) == []


def test_pause_placement(platform: Platform) -> None:
    assert platform.pause_placement(first_level_id="", placement_ids=[]) == []


def test_set_targeting_options(platform: Platform) -> None:
    placement_ids, result, _ = platform.set_targeting_options(first_level_id="", placement_ids=[], locations=[], periods=[])
    assert placement_ids == []
    assert result == []


def test_get_targeting_options(platform: Platform) -> None:
    assert platform.get_targeting_options(first_level_id="", placement_ids=[]) == []


def test_valiadte_targeting_options(platform: Platform) -> None:
    assert platform.validate_targeting_options(first_level_id="", placement_ids=[], locations=[], periods=[]) == []


def test_to_format_periods() -> None:
    assert Platform.to_format_periods([]) == []


def test_from_format_periods() -> None:
    assert Platform.from_format_periods([]) == []


def test_to_format_locations() -> None:
    assert Platform.to_format_locations([]) == []


def test_from_format_locations() -> None:
    assert Platform.from_format_locations([]) == []


def test_location_to_h3() -> None:
    assert Platform.location_to_h3(
        [(-91, 1233, 123), (-55, 1233, 123), (-1, -1, 200000), (55.200835, 30.226964, 1.301), (55.200835, 30.226964, 0.186), (42.546970, -93.775713, 1.404)]
    ) == [
        "8075fffffffffff",
        "871f6b265ffffff",
        "891f6b26503ffff",
        "87262bc6bffffff",
    ]
