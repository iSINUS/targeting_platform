"""Tests for `platform_meta` module."""

import json
import os
from typing import Any, Dict, List, Tuple
import pytest
from targeting_platform import PlatformDV360 as Platform
from targeting_platform.platform import LocationFormats

CURRENT_DIR = os.path.dirname(os.path.realpath(__file__))


@pytest.fixture(scope="session")  # type: ignore
def platform() -> Platform:
    """Create platform object.

    Returns
    -------
        Platform: platform object

    """
    with open(os.path.join(CURRENT_DIR, "../../secrets/dv360.json"), "rb") as handle:
        credentials = json.load(handle)
    platform = Platform(credentials=credentials, integration_code="OG")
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
    with open(os.path.join(CURRENT_DIR, f"fixtures/dv360/{fixture_name}.txt"), "r") as handle:
        fixtures = handle.read()
    return list(eval(fixtures))


@pytest.mark.parametrize("first_level_id,expected", _testdata("test_validate_credentials"))  # type: ignore
def test_validate_credentials(platform: Platform, first_level_id: str, expected: bool) -> None:
    assert platform.validate_credentials(first_level_id) == expected


@pytest.mark.parametrize("first_level_id,expected", _testdata("test_validate_credentials_wrong"))  # type: ignore
def test_validate_credentials_wrong(platform_wrong: Platform, first_level_id: str, expected: bool) -> None:
    assert platform_wrong.validate_credentials(first_level_id) == expected


def test_get_locations_max(platform: Platform) -> None:
    assert platform.get_locations_max() == 10000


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
    result = platform.get_all_placements(first_level_id=first_level_id, second_level_id=second_level_id, third_level_id=third_level_id, is_force_update=is_force_update)[
        "placements"
    ]
    if result:
        assert result[0] == expected
    else:
        assert {} == expected


@pytest.mark.parametrize("first_level_id,placement_id,expected", _testdata("test_get_placement"))  # type: ignore
def test_get_placement(platform: Platform, first_level_id: str, placement_id: str, expected: Any) -> None:
    assert platform.get_placement(first_level_id=first_level_id, placement_id=placement_id, is_force_update=True) == expected
    assert platform.get_placement(first_level_id=first_level_id, placement_id=placement_id, is_force_update=False) == expected


@pytest.mark.parametrize("first_level_id,second_level_id,third_level_id,placement_id,num_dublicates", _testdata("test_placement_lifecycle"))  # type: ignore
def test_placement_lifecycle(platform: Platform, first_level_id: str, second_level_id: str, third_level_id: str, placement_id: str, num_dublicates: int) -> None:
    before_placements = platform.get_all_placements(first_level_id=first_level_id, second_level_id=second_level_id, third_level_id=third_level_id)["placements"]
    # Create dublicates
    duplicated_placement_ids = platform.duplicate_placement(
        first_level_id=first_level_id, placement_id=placement_id, suffixes=[f" - Integration Test # {i}" for i in range(num_dublicates)]
    )
    platform.pause_placement(first_level_id=first_level_id, placement_ids=duplicated_placement_ids)
    process_placements = platform.get_all_placements(first_level_id=first_level_id, second_level_id=second_level_id, third_level_id=third_level_id)["placements"]
    # Delete dublicates
    deleted_placement_ids = platform.delete_placement(first_level_id=first_level_id, placement_ids=duplicated_placement_ids)
    final_placements = platform.get_all_placements(first_level_id=first_level_id, second_level_id=second_level_id, third_level_id=third_level_id)["placements"]

    assert len(duplicated_placement_ids) == num_dublicates
    assert len(before_placements) + num_dublicates == len(process_placements)
    assert set([placement["entityStatus"] for placement in process_placements if placement["lineItemId"] in duplicated_placement_ids]) == set(["ENTITY_STATUS_PAUSED"])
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
    platform.clear_placement(first_level_id=first_level_id, placement_ids=placement_ids)
    _, duplicated_placement_ids, _ = platform.set_targeting_options(
        first_level_id=first_level_id, placement_ids=placement_ids, locations=locations, periods=periods, format=format, is_set_in_each_placement=is_set_in_each_placement
    )
    assert len(duplicated_placement_ids) == (sum([len(location) for location in locations]) // platform.get_locations_max())
    assert platform.get_targeting_options(first_level_id=first_level_id, placement_ids=placement_ids, format=format, is_force_update=True) == list(
        zip([location[: platform.get_locations_max()] for location in locations], periods)
    )
    if duplicated_placement_ids:
        assert platform.get_targeting_options(first_level_id=first_level_id, placement_ids=duplicated_placement_ids, format=format, is_force_update=True) == list(
            zip([location[platform.get_locations_max() :] for location in locations], periods)
        )
        platform.delete_placement(first_level_id=first_level_id, placement_ids=duplicated_placement_ids)


@pytest.mark.parametrize("first_level_id,placement_ids,locations,periods,format,is_set_in_each_placement", _testdata("test_set_targeting_options_sdf"))  # type: ignore
def test_set_targeting_options_sdf(
    platform: Platform,
    first_level_id: str,
    placement_ids: List[str],
    locations: List[List[str] | List[Tuple[float, float, float]]],
    periods: List[List[Tuple[str, Tuple[int, int]]]],
    format: LocationFormats,
    is_set_in_each_placement: bool,
) -> None:
    _, duplicated_placement_ids, df = platform.set_targeting_options(
        first_level_id=first_level_id, placement_ids=placement_ids, locations=locations, periods=periods, format=format, is_set_in_each_placement=is_set_in_each_placement
    )
    expected_duplicates_num = len(locations[0]) // platform.get_locations_max()
    assert len(duplicated_placement_ids) == expected_duplicates_num
    assert sum([len(v.split(");(")) for v in df[df["Line Item Id"].isin(placement_ids)]["Proximity Targeting"].to_list()]) == len(
        [v for location in locations for v in location[: platform.get_locations_max()]]
    )
    if duplicated_placement_ids:
        assert sum([len(v.split(");(")) for v in df[~df["Line Item Id"].isin(placement_ids)]["Proximity Targeting"].to_list()]) == len(
            [v for location in locations for v in location[platform.get_locations_max() :]]
        )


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
    platform.clear_placement(first_level_id=first_level_id, placement_ids=placement_ids)
    set_duplicated_placement_ids, duplicated_placement_ids, _ = platform.set_targeting_options(
        first_level_id=first_level_id, placement_ids=placement_ids, locations=locations, periods=periods, format=format, is_set_in_each_placement=is_set_in_each_placement
    )
    assert platform.validate_targeting_options(first_level_id=first_level_id, placement_ids=set_duplicated_placement_ids, locations=locations, periods=periods, format=format) == [
        (True, True)
    ] * len(set_duplicated_placement_ids)
    if duplicated_placement_ids:
        platform.delete_placement(first_level_id=first_level_id, placement_ids=duplicated_placement_ids)


@pytest.mark.parametrize("first_level_id,placement_ids,lineitem_type,expected", _testdata("test_clear_placement"))  # type: ignore
def test_clear_placement(platform: Platform, first_level_id: str, placement_ids: List[str], lineitem_type: str, expected: Any) -> None:
    result = platform.clear_placement(first_level_id=first_level_id, placement_ids=placement_ids)
    if lineitem_type == "YOUTUBE":
        assert set(result["Line Item Id"].to_list()) == set(expected)  # type: ignore
        assert set(result["Daypart Targeting"].to_list()) == {""}  # type: ignore
        assert set(result["Proximity Targeting"].to_list()) == {""}  # type: ignore
    else:
        assert result == expected
        assert platform.get_targeting_options(first_level_id=first_level_id, placement_ids=placement_ids, format=LocationFormats.h3, is_force_update=True) == [([], [])] * len(
            placement_ids
        )


@pytest.mark.parametrize("first_level_id,placement_ids,locations,periods,format,expected", _testdata("test_get_targeting_options"))  # type: ignore
def test_get_targeting_options(
    platform: Platform,
    first_level_id: str,
    placement_ids: List[str],
    locations: List[List[str] | List[Tuple[float, float, float]]],
    periods: List[List[Tuple[str, Tuple[int, int]]]],
    format: LocationFormats,
    expected: Any,
) -> None:
    platform.clear_placement(first_level_id=first_level_id, placement_ids=placement_ids)
    platform.set_targeting_options(
        first_level_id=first_level_id,
        placement_ids=placement_ids,
        locations=locations,
        periods=periods,
        format=format,
        is_set_in_each_placement=False,
    )
    assert platform.get_targeting_options(first_level_id=first_level_id, placement_ids=placement_ids, format=format, is_force_update=True) == expected
    assert platform.get_targeting_options(first_level_id=first_level_id, placement_ids=placement_ids, format=format, is_force_update=False) == expected


@pytest.mark.parametrize("first_level_id,placement_ids", _testdata("test_pause_placement_sdf"))  # type: ignore
def test_pause_placement_sdf(platform: Platform, first_level_id: str, placement_ids: List[str]) -> None:
    result = platform.pause_placement(first_level_id=first_level_id, placement_ids=placement_ids)
    assert set(result["Line Item Id"].to_list()) == set(placement_ids)  # type: ignore
    assert set(result["Status"].to_list()) == {"Paused"}  # type: ignore


@pytest.mark.parametrize("first_level_id,placement_ids", _testdata("test_delete_placement_sdf"))  # type: ignore
def test_delete_placement_sdf(platform: Platform, first_level_id: str, placement_ids: List[str]) -> None:
    result = platform.delete_placement(first_level_id=first_level_id, placement_ids=placement_ids)
    assert set(result["Line Item Id"].to_list()) == set(placement_ids)  # type: ignore
    assert set(result["Status"].to_list()) == {"Archived"}  # type: ignore


@pytest.mark.parametrize("first_level_id,placement_ids", _testdata("test_get_targeting_options_sdf"))  # type: ignore
def test_get_targeting_options_sdf(platform: Platform, first_level_id: str, placement_ids: List[str]) -> None:
    assert platform.get_targeting_options(first_level_id=first_level_id, placement_ids=placement_ids, format=LocationFormats.h3, is_force_update=True) != [([], [])]
