"""Tests for the Basetime API module."""
import os

import pytest
import requests

from baec.measurements.io.basetime.api import get_data_from_basetime_api


@pytest.fixture
def basetime_api_env(monkeypatch):
    """Fixture to set the Basetime API environment variables."""
    monkeypatch.setenv("BASETIME_KEY_ID", "test_key_id")
    monkeypatch.setenv("BASETIME_ACCESS_KEY", "test_secret_key")


@pytest.fixture
def mock_send_sucess(mocker):
    """Fixture to mock the requests.Session.send method and return successful response."""

    mock_response = mocker.Mock(status_code=200)
    mock_response.json.return_value = {"Measurements": {}}

    return mocker.patch.object(
        requests.Session,
        "send",
        return_value=mock_response,
    )


@pytest.fixture
def mock_send_error(mocker):
    """Fixture to mock the requests.Session.send method and return an error response."""
    mock_response = mocker.Mock(status_code=500)
    mock_response.json.return_value = {"error": "Internal Server Error"}

    return mocker.patch.object(
        requests.Session,
        "send",
        return_value=mock_response,
    )


def test_get_data_from_basetime_api_basetime_key_id_not_in_env(basetime_api_env):
    """Test for the case when BASETIME_KEY_ID is not in the environment."""
    del os.environ["BASETIME_KEY_ID"]

    with pytest.raises(
        RuntimeError, match=r"Basetime access key id is not set in environment"
    ):
        get_data_from_basetime_api(project_name="8446 Eli Lilly", point_name="ZB01")


def test_get_data_from_basetime_api_basetime_access_key_not_in_env(basetime_api_env):
    """Test for the case when BASETIME_ACCESS_KEY is not in the environment."""
    del os.environ["BASETIME_ACCESS_KEY"]

    with pytest.raises(
        RuntimeError, match=r"Basetime access key is not set in environment"
    ):
        get_data_from_basetime_api(project_name="8446 Eli Lilly", point_name="ZB01")


def test_get_data_from_basetime_api_success(basetime_api_env, mock_send_sucess):
    """Test for the get_data_from_basetime_api function."""
    result = get_data_from_basetime_api(
        project_name="8446 Eli Lilly", point_name="ZB01"
    )

    assert result == {"Measurements": {}}
    mock_send_sucess.assert_called_once()

    prepared_request = mock_send_sucess.call_args[0][0]
    assert prepared_request.method == "GET"
    assert prepared_request.headers["Project"] == "8446 Eli Lilly"
    assert prepared_request.headers["Point_ID"] == "ZB01"
    assert "Authorization" in prepared_request.headers


def test_get_data_from_basetime_api_error(basetime_api_env, mock_send_error):
    """Test for the case when the Basetime API returns an error."""
    with pytest.raises(
        RuntimeError, match=r"Basetime API request failed with status code 500"
    ):
        get_data_from_basetime_api(project_name="8446 Eli Lilly", point_name="ZB01")


def test_get_data_from_basetime_api_success_with_session(
    basetime_api_env, mock_send_sucess
):
    """Test for the get_data_from_basetime_api function when a session is provided."""
    session = requests.Session()
    result = get_data_from_basetime_api(
        project_name="8446 Eli Lilly", point_name="ZB01", session=session
    )

    assert result == {"Measurements": {}}
    mock_send_sucess.assert_called_once()
