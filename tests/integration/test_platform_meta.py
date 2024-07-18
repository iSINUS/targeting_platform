"""Tests for `platform_meta` module."""

import json
import os
from typing import Any, Dict, List, Tuple
import pytest
from targeting_platform import PlatformMeta as Platform
from facebook_business.adobjects.adset import AdSet

from targeting_platform.platform import LocationFormats

CURRENT_DIR = os.path.dirname(os.path.realpath(__file__))


@pytest.fixture(scope="session")  # type: ignore
def platform() -> Platform:
    """Create platform object.

    Returns
    -------
        Platform: platform object

    """
    with open(os.path.join(CURRENT_DIR, "../../secrets/meta.json"), "rb") as handle:
        credentials = json.load(handle)
    platform = Platform(credentials=credentials)
    return platform


@pytest.fixture(scope="session")  # type: ignore
def platform_wrong() -> Platform:
    """Create platform object.

    Returns
    -------
        Platform: platform object

    """
    platform = Platform(credentials={})
    return platform


def _testdata(fixture_name: str) -> List[Any]:
    with open(os.path.join(CURRENT_DIR, f"fixtures/meta/{fixture_name}.txt"), "r") as handle:
        fixtures = handle.read()
    return list(eval(fixtures))


@pytest.mark.parametrize("first_level_id,expected", _testdata("test_validate_credentials"))  # type: ignore
def test_validate_credentials(platform: Platform, first_level_id: str, expected: bool) -> None:
    assert platform.validate_credentials(first_level_id) == expected


@pytest.mark.parametrize("first_level_id,expected", _testdata("test_validate_credentials_wrong"))  # type: ignore
def test_validate_credentials_wrong(platform_wrong: Platform, first_level_id: str, expected: bool) -> None:
    assert platform_wrong.validate_credentials(first_level_id) == expected


def test_get_locations_max(platform: Platform) -> None:
    assert platform.get_locations_max() == 200


@pytest.mark.parametrize("first_level_id,second_level_ids,only_placements,no_placements,is_force_update,expected", _testdata("test_get_catalog_wrong"))  # type: ignore
def test_get_catalog_wrong(
    platform_wrong: Platform,
    first_level_id: str,
    second_level_ids: List[str] | None,
    only_placements: bool,
    no_placements: bool,
    is_force_update: bool,
    expected: Dict[str, Any],
) -> None:
    assert (
        platform_wrong.get_catalog(
            first_level_id=first_level_id,
            second_level_ids=second_level_ids,
            only_placements=only_placements,
            no_placements=no_placements,
            is_force_update=is_force_update,
        )
        == expected
    )


@pytest.mark.parametrize("first_level_id,second_level_ids,only_placements,no_placements,is_force_update,expected", _testdata("test_get_catalog"))  # type: ignore
def test_get_catalog(
    platform: Platform,
    first_level_id: str,
    second_level_ids: List[str] | None,
    only_placements: bool,
    no_placements: bool,
    is_force_update: bool,
    expected: Dict[str, Any],
) -> None:
    result = platform.get_catalog(
        first_level_id=first_level_id,
        second_level_ids=second_level_ids,
        only_placements=only_placements,
        no_placements=no_placements,
        is_force_update=is_force_update,
    )
    assert result == expected


@pytest.mark.parametrize("first_level_id,second_level_id,third_level_id,is_force_update,expected", _testdata("test_get_all_placements"))  # type: ignore
def test_get_all_placements(
    platform: Platform,
    first_level_id: str,
    second_level_id: str | None,
    third_level_id: str | None,
    is_force_update: bool,
    expected: Dict[str, Any],
) -> None:
    result = platform.get_all_placements(first_level_id=first_level_id, second_level_id=second_level_id, third_level_id=third_level_id, is_force_update=is_force_update)
    result = {"placements": [{k: v for k, v in placement.items() if k != "updated_time"} for placement in result.get("placements", [])]}
    assert result == expected


@pytest.mark.parametrize("first_level_id,placement_id,expected", _testdata("test_get_placement"))  # type: ignore
def test_get_placement(platform: Platform, first_level_id: str, placement_id: str, expected: Any) -> None:
    assert platform.get_placement(first_level_id=first_level_id, placement_id=placement_id, is_force_update=True).get("id", "") == expected
    assert platform.get_placement(first_level_id=first_level_id, placement_id=placement_id, is_force_update=False).get("id", "") == expected


@pytest.mark.parametrize("first_level_id,second_level_id,placement_id,num_dublicates", _testdata("test_placement_lifecycle"))  # type: ignore
def test_placement_lifecycle(platform: Platform, first_level_id: str, second_level_id: str, placement_id: str, num_dublicates: int) -> None:
    before_placements = platform.get_all_placements(first_level_id=first_level_id, second_level_id=second_level_id)["placements"]
    # Create dublicates
    duplicated_placement_ids = platform.duplicate_placement(
        first_level_id=first_level_id, placement_id=placement_id, suffixes=[f" - Integration Test # {i}" for i in range(num_dublicates)]
    )
    platform.pause_placement(first_level_id=first_level_id, placement_ids=duplicated_placement_ids)
    process_placements = platform.get_all_placements(first_level_id=first_level_id, second_level_id=second_level_id)["placements"]
    # Delete dublicates
    deleted_placement_ids = platform.delete_placement(first_level_id=first_level_id, placement_ids=duplicated_placement_ids)
    final_placements = platform.get_all_placements(first_level_id=first_level_id, second_level_id=second_level_id)["placements"]

    assert len(duplicated_placement_ids) == num_dublicates
    assert len(before_placements) + num_dublicates == len(process_placements)
    assert set([placement["status"] for placement in process_placements if placement["id"] in duplicated_placement_ids]) == set([AdSet.Status.paused])
    assert set(deleted_placement_ids) == set(duplicated_placement_ids)
    assert len(before_placements) == len(final_placements)


@pytest.mark.parametrize("first_level_id,placement_ids,locations,periods,format,is_set_in_each_placement", _testdata("test_set_targeting_options"))  # type: ignore
def test_set_targeting_options(
    platform: Platform,
    first_level_id: str,
    placement_ids: List[str],
    locations: List[List[str] | List[Tuple[float, float, float]]],
    periods: List[List[Tuple[str, Tuple[int, int]]]],
    format: LocationFormats,
    is_set_in_each_placement: bool,
) -> None:
    _, duplicated_placement_ids, _ = platform.set_targeting_options(
        first_level_id=first_level_id, placement_ids=placement_ids, locations=locations, periods=periods, format=format, is_set_in_each_placement=is_set_in_each_placement
    )
    assert platform.get_targeting_options(first_level_id=first_level_id, placement_ids=placement_ids, format=format) == list(
        zip([location[: platform.get_locations_max()] for location in locations], periods)
    )
    if duplicated_placement_ids:
        assert platform.get_targeting_options(first_level_id=first_level_id, placement_ids=duplicated_placement_ids, format=format) == list(
            zip([location[platform.get_locations_max() :] for location in locations], periods)
        )
        platform.delete_placement(first_level_id=first_level_id, placement_ids=duplicated_placement_ids)


@pytest.mark.parametrize("first_level_id,placement_ids,locations,periods,format,is_set_in_each_placement", _testdata("test_validate_targeting_options"))  # type: ignore
def test_validate_targeting_options(
    platform: Platform,
    first_level_id: str,
    placement_ids: List[str],
    locations: List[List[str] | List[Tuple[float, float, float]]],
    periods: List[List[Tuple[str, Tuple[int, int]]]],
    format: LocationFormats,
    is_set_in_each_placement: bool,
) -> None:
    set_duplicated_placement_ids, duplicated_placement_ids, _ = platform.set_targeting_options(
        first_level_id=first_level_id, placement_ids=placement_ids, locations=locations, periods=periods, format=format, is_set_in_each_placement=is_set_in_each_placement
    )
    assert platform.validate_targeting_options(first_level_id=first_level_id, placement_ids=set_duplicated_placement_ids, locations=locations, periods=periods, format=format) == [
        (True, True)
    ] * len(set_duplicated_placement_ids)
    if duplicated_placement_ids:
        platform.delete_placement(first_level_id=first_level_id, placement_ids=duplicated_placement_ids)


@pytest.mark.parametrize("first_level_id,placement_ids", _testdata("test_clear_placement"))  # type: ignore
def test_pause_placement(platform: Platform, first_level_id: str, placement_ids: List[str]) -> None:
    assert platform.pause_placement(first_level_id=first_level_id, placement_ids=placement_ids) == placement_ids
    for placement_id in placement_ids:
        assert platform.get_placement(first_level_id=first_level_id, placement_id=placement_id, is_force_update=True).get("status", "") == "PAUSED"


@pytest.mark.parametrize("first_level_id,placement_ids", _testdata("test_clear_placement"))  # type: ignore
def test_clear_placement(platform: Platform, first_level_id: str, placement_ids: List[str]) -> None:
    assert platform.clear_placement(first_level_id=first_level_id, placement_ids=placement_ids) == placement_ids
    assert (
        platform.get_targeting_options(first_level_id=first_level_id, placement_ids=placement_ids, format=LocationFormats.h3, is_force_update=True)
        == [(["87194ad32ffffff"], [("SUNDAY", (0, 1))])] * 2
    )


@pytest.mark.parametrize("first_level_id,placement_ids,format,expected", _testdata("test_get_targeting_options"))  # type: ignore
def test_get_targeting_options(platform: Platform, first_level_id: str, placement_ids: List[str], format: LocationFormats, expected: Any) -> None:
    assert platform.get_targeting_options(first_level_id=first_level_id, placement_ids=placement_ids, format=format, is_force_update=True) == expected
    assert platform.get_targeting_options(first_level_id=first_level_id, placement_ids=placement_ids, format=format, is_force_update=False) == expected
