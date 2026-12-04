"""Conversion from Basetime API response data to Settlement Rod Series measurements."""
from __future__ import annotations

import getpass
import json
import os
import re
from datetime import datetime
from os import PathLike
from typing import Dict, Tuple

import pandas as pd
import pyproj
import requests
from pandas._typing import ReadCsvBuffer

from baec.coordinates import CoordinateReferenceSystems
from baec.measurements.io.basetime.credentials import BasetimeCredentials
from baec.measurements.measurement_device import MeasurementDevice
from baec.measurements.settlement_rod_measurement import (
    SettlementRodMeasurement,
    StatusMessage,
    StatusMessageLevel,
)
from baec.measurements.settlement_rod_measurement_series import (
    SettlementRodMeasurementSeries,
)
from baec.project import Project


def _convert_epsg_string_to_list_int(epsg_string: str) -> list:
    """
    Converts a Basetime coordinate projection to a list of string containing the EPSG codes.

    Input: Basetime coordinate string (for example: "RDNAPTrans (28992,5709)")

    Output: list of EPSG numbers (for example: [28992,5709])

    If list has a length of 2, XY and Z projection are present.
    If the list has a length of 1, only the XY projection is present.
    If the list is empty, no projection could be transformed.
    """
    pattern = r"\((\d+)(?:,(\d+))?\)"
    matches = re.findall(pattern, epsg_string)

    if matches:
        if matches[0][1]:
            num1, num2 = map(int, matches[0])
            return [num1, num2]
        else:
            num1 = int(matches[0][0])
            return [num1]
    else:
        return []


def measurements_from_basetime_response(
    response: requests.Response,
) -> SettlementRodMeasurementSeries:
    """Convert Basetime API response data to Settlement Rod Series measurements.
    
    Parameters
    ----------
    response : requests.Response
        The response object from the Basetime API.
        
    
    Returns
    -------
    SettlementRodMeasurementSeries
        The converted settlement rod measurement series.
        
    Raises
    ------
    RuntimeError
        If the response status code is not 200.
    """
    # Check that response is 200, raise an error otherwise
    if response.status_code != 200:
        raise RuntimeError(
            f"Basetime API request failed with status code: {response.status_code} and response text: {response.text}"
        )

    data = response.json()

    list_epsg_codes = _convert_epsg_string_to_list_int(data["Coordinate projection"])

    coordinate_reference_systems = (
        CoordinateReferenceSystems(
            pyproj.CRS.from_user_input(list_epsg_codes[0]),
            (
                pyproj.CRS.from_user_input(list_epsg_codes[1])
                if len(list_epsg_codes) == 2
                else (
                    pyproj.CRS.from_user_input(list_epsg_codes[0])
                    if len(list_epsg_codes) == 1
                    else None
                )
            ),
        )
        if list_epsg_codes
        else CoordinateReferenceSystems(None, None)
    )

    baec_project = Project(
        id_=data["Project uuid"],
        name=data["Project name"],
    )
    object_id = data["Object ID"]

    list_of_measurements = []
    for date_measurement in data["Measurements"]:
        measurement = data["Measurements"][date_measurement]

        if measurement["Error Codes"] in [" ", "[]"]:
            status_messages = [
                StatusMessage(
                    code=7000,
                    description="Measurement approved",
                    level=StatusMessageLevel.OK,
                )
            ]
        else:
            try:
                error_string_list = measurement["Error Codes"][1:-1].split(",")
                error_integer_list = [int(num) for num in error_string_list]
            except (ValueError, TypeError):
                error_integer_list = [7000]
            status_messages = []
            for error_code in error_integer_list:
                # TODO: implement actual messages and not only error code.
                status_messages.append(
                    StatusMessage(
                        code=error_code,
                        description="Actual description not correctly parsed yet. Level set to error, but might be less severe.",
                        level=StatusMessageLevel.ERROR,
                    )
                )

        if data["Project type"] == "SettlementRods":
            rod_bottom_z = measurement["Coordinates Soil"]["Height groundplate"]
            ground_surface_z = measurement["Coordinates Soil"]["Height Soil"]
        else:
            rod_bottom_z = float("nan")
            ground_surface_z = float("nan")

        # TODO: This code might need correction, since in the past rod_top_z = measurement["Coordinates Local"]["Northing"]["Height"]. A question was made to Basetime to confirm the correct value.
        vertical_offset = measurement["Vertical offset (meters)"]
        if vertical_offset is not None and rod_bottom_z is not None:
            rod_top_z = rod_bottom_z + vertical_offset
        else:
            rod_top_z = float("nan")

        test_measurement = SettlementRodMeasurement(
            project=baec_project,
            device=MeasurementDevice(
                id_=measurement["Device name"],
                qr_code=measurement["QR-code"],
            ),
            object_id=object_id,
            date_time=datetime.strptime(date_measurement, "%Y-%m-%dT%H:%M:%S"),
            coordinate_reference_systems=coordinate_reference_systems,
            rod_top_x=measurement["Coordinates Local"]["Easting"] or float("nan"),
            rod_top_y=measurement["Coordinates Local"]["Northing"] or float("nan"),
            rod_top_z=rod_top_z,
            rod_length=measurement["Vertical offset (meters)"] or float("nan"),
            rod_bottom_z=rod_bottom_z or float("nan"),
            ground_surface_z=ground_surface_z or float("nan"),
            status_messages=status_messages,
            temperature=measurement["Temperature (Celsius)"] or float("nan"),
            voltage=measurement["Voltage Locator One (mV)"] or float("nan"),
        )

        list_of_measurements.append(test_measurement)

    return SettlementRodMeasurementSeries(list_of_measurements)
