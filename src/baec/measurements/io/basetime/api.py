"""Module for getting data from Basetime Restful API."""


import os
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest
from botocore.credentials import Credentials

BASETIME_API_GET_DATA_URL = "https://parvamoti-restful.basetime.nl/get-data"
"""Default API URL for Basetime Restful API."""
BASETIME_API_REGION = "eu-west-1"
"""Default API region for Basetime Restful API."""


@dataclass
class BasetimeApiGetDataRequest:
    """Class to hold request data for Basetime API get-data endpoint."""

    project_name: str
    """The name of the project."""
    point_name: str
    """The name of the measurement point."""
    api_url: str = BASETIME_API_GET_DATA_URL
    """The URL for the Basetime API. Defaults to BASETIME_API_GET_DATA_URL."""
    api_region: str = BASETIME_API_REGION
    """The API region for the Basetime API. Defaults to BASETIME_API_REGION."""
    start_date: datetime | None = None
    """The start date for the data request."""
    end_date: datetime | None = None
    """The end date for the data request."""

    def __post_init__(self):
        """Post-initialization processing for BasetimeApiRequest."""
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("start_date cannot be after end_date.")

        # Add local time zone to dates (if not already set)
        if self.start_date and self.start_date.tzinfo is None:
            self.start_date = self.start_date.replace(
                tzinfo=datetime.now().astimezone().tzinfo
            )
        if self.end_date and self.end_date.tzinfo is None:
            self.end_date = self.end_date.replace(
                tzinfo=datetime.now().astimezone().tzinfo
            )

    @property
    def start_date_utc(self) -> datetime | None:
        """Return the start date in UTC."""
        if self.start_date:
            return self.start_date.astimezone(timezone.utc)
        return None

    @property
    def end_date_utc(self) -> datetime | None:
        """Return the end date in UTC."""
        if self.end_date:
            return self.end_date.astimezone(timezone.utc)
        return None


def get_data_from_basetime_api(
    project_name: str,
    point_name: str,
    api_region: str = BASETIME_API_REGION,
    api_url: str = BASETIME_API_GET_DATA_URL,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    session: requests.Session | None = None,
) -> dict:
    """Request measurement data to the Basetime API get-data endpoint and return the response.

    Method expects that the following environment variables are set:
    - BASETIME_KEY_ID: The Basetime access key ID.
    - BASETIME_ACCESS_KEY: The Basetime access key.

    Parameters
    ----------
    project_name : str
        The name of the project.
    point_name : str
        The name of the point.
    api_region : str, optional
        The API region to use. Defaults to BASETIME_API_REGION.
    api_url : str, optional
        The URL for the Basetime API get-data endpoint. Defaults to BASETIME_API_GET_DATA_URL.
    start_date : datetime | None, optional
        The start date for the data request.
    end_date : datetime | None, optional
        The end date for the data request.
    session : requests.Session | None, optional
        The requests session to use. If None, a new session will be created.

    Returns
    -------
    dict
        The JSON response from the Basetime API, if the response is successful (status code 200).

    Raises
    ------
    RuntimeError
        If the Basetime access key ID or access key is not set in the environment.
        If the Basetime API request fails (status code not 200).
    """
    # Get credentials from the environment
    access_key = os.getenv("BASETIME_KEY_ID")
    secret_key = os.getenv("BASETIME_ACCESS_KEY")
    if not access_key:
        raise RuntimeError(
            "Basetime access key id is not set in environment. It must be set as BASETIME_KEY_ID."
        )
    if not secret_key:
        raise RuntimeError(
            "Basetime access key is not set in environment. It must be set as BASETIME_ACCESS_KEY."
        )

    # Add local time zone to dates (if not already set)
    if start_date and start_date.tzinfo is None:
        start_date = start_date.replace(tzinfo=datetime.now().astimezone().tzinfo)
    if end_date and end_date.tzinfo is None:
        end_date = end_date.replace(tzinfo=datetime.now().astimezone().tzinfo)

    # Set up the credentials and request to sign
    credentials = Credentials(access_key, secret_key)

    # Create an AWSRequest object with the URL and method
    aws_request = AWSRequest(method="GET", url=api_url)

    # Sign the request using Signature Version 4
    SigV4Auth(credentials, "execute-api", api_region).add_auth(aws_request)

    # Adding the project name and point ID to the request header.
    aws_request.headers["Project"] = project_name
    aws_request.headers["Point_ID"] = point_name

    # Add datetimes in UTC to the request header (if available)
    if start_date:
        aws_request.headers["Start_Date"] = str(start_date.astimezone(timezone.utc))
    if end_date:
        aws_request.headers["End_Date"] = str(end_date.astimezone(timezone.utc))

    # Convert the signed AWSRequest into a normal requests request
    request = requests.Request(
        method=aws_request.method,
        url=aws_request.url,
        headers=dict(aws_request.headers),
    )

    # Create a new session if not given or if the URL does not match the existing session's base URL.
    if session is None or session.headers.get("Host") != urlparse(api_url).netloc:
        session = requests.Session()
    prepared_request = request.prepare()
    response = session.send(prepared_request)

    # Raise an error if the response is not successful
    if response.status_code != 200:
        raise RuntimeError(
            f"Basetime API request failed with status code {response.status_code}: {response.text}"
        )

    # Return the JSON response
    return response.json()
