"""Tests for Basetime conversion functions."""

import json

import pyproj

from baec.measurements.io.basetime.conversion import (
    _convert_epsg_string_to_list_int,
    measurements_from_basetime_response,
)
from baec.measurements.settlement_rod_measurement import SettlementRodMeasurementStatus
from baec.measurements.settlement_rod_measurement_series import (
    SettlementRodMeasurementSeries,
)


def test_convert_epsg_string_to_list_int() -> None:
    """Test conversion of EPSG string to list of integers."""

    # Typical example with two coordinate systems
    epsg_string = "RDNAPTrans (28992,5709)"
    expected_result = [28992, 5709]
    assert _convert_epsg_string_to_list_int(epsg_string) == expected_result

    # Example with a single coordinate system
    epsg_string = "RDNAPTrans (28992)"
    expected_result = [28992]
    assert _convert_epsg_string_to_list_int(epsg_string) == expected_result

    # Example with no coordinate systems
    epsg_string = "RDNAPTrans ()"
    expected_result = []
    assert _convert_epsg_string_to_list_int(epsg_string) == expected_result


def test_measurements_from_basetime_response() -> None:
    """Test conversion of Basetime response data to settlement rod measurements."""

    # Load response data from json file
    with open(
        r"tests/measurements/io/basetime/files/basetime_api_response.json", "r"
    ) as f:
        response_data = json.load(f)

    # Check that the returned object is of the correct type
    rod_series = measurements_from_basetime_response(response_data=response_data)
    assert isinstance(rod_series, SettlementRodMeasurementSeries)

    # Check project, device, object id and coordinate systems
    assert rod_series.project.id == "2b9a308c-7b38-40a7-a711-8c4be215c9c4"
    assert rod_series.project.name == "8446 Eli Lilly"
    assert rod_series.device.id == "BR_001"
    assert rod_series.device.qr_code == "AD-C0-10-04-3C"
    assert rod_series.object_id == "ZB01"
    assert rod_series.coordinate_reference_systems.horizontal == pyproj.CRS(
        "EPSG:28992"
    )
    assert rod_series.coordinate_reference_systems.vertical == pyproj.CRS("EPSG:5709")

    # Check measurements
    assert len(rod_series.measurements) == 2
    # Measurement 1
    m1 = rod_series.measurements[0]
    assert m1.rod_top_x == 89953.101
    assert m1.rod_top_y == 464831.254
    assert m1.rod_top_z == -0.41 + 2.0
    assert m1.rod_length == 2.0
    assert m1.rod_bottom_z == -0.41
    assert m1.ground_surface_z == 0.247
    assert len(m1.status_messages) == 1
    assert m1.status_messages[0].code == 7000
    assert m1.status == SettlementRodMeasurementStatus.OK

    # Measurement 2
    m2 = rod_series.measurements[1]
    assert m2.rod_top_x == 89953.102
    assert m2.rod_top_y == 464831.256
    assert m2.rod_top_z == -0.415 + 2.0
    assert m2.rod_length == 2.0
    assert m2.rod_bottom_z == -0.415
    assert m2.ground_surface_z == 0.26
    assert len(m2.status_messages) == 1
    assert m2.status_messages[0].code == 7000
    assert m2.status == SettlementRodMeasurementStatus.OK
