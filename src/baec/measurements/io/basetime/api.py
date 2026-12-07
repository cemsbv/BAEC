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
BASETIME_API_GET_PROJECTS_URL = "https://parvamoti-restful.basetime.nl/get-projects"
"""Default API URL for Basetime Restful API get-projects endpoint."""
BASETIME_API_REGION = "eu-west-1"
"""Default API region for Basetime Restful API."""


def _send_request_to_basetime_api(
    api_url: str,
    api_region: str = BASETIME_API_REGION,
    specific_headers: dict | None = None,
    method: str = "GET",
    session: requests.Session | None = None,
) -> dict:
    """Send a signed request to the Basetime API and return the JSON response.

    Method expects that the following environment variables are set:
    - BASETIME_ACCESS_KEY: The Basetime access key.
    - BASETIME_SECRET_KEY: The Basetime secret key.

    Parameters
    ----------
    api_url : str
        The URL of the Basetime API endpoint.
    api_region : str
        The API region to use.
    specific_headers : dict | None
        Specific headers to include in the request.
    method : str
        The HTTP method to use for the request.
    session : requests.Session | None
        The requests session to use. If None, a new session will be created.

    Returns
    -------
    dict
        The JSON response from the Basetime API.

    Raises
    ------
    RuntimeError
        If the Basetime API request fails or if the required environment variables are not set.
    """
    # Get credentials from the environment
    access_key = os.getenv("BASETIME_ACCESS_KEY")
    secret_key = os.getenv("BASETIME_SECRET_KEY")
    if not access_key:
        raise RuntimeError(
            "Basetime access key is not set in environment. It must be set as BASETIME_ACCESS_KEY."
        )
    if not secret_key:
        raise RuntimeError(
            "Basetime secret key is not set in environment. It must be set as BASETIME_SECRET_KEY."
        )

    # Set up the credentials and request to sign
    credentials = Credentials(access_key, secret_key)

    # Create an AWSRequest object with the URL and method
    aws_request = AWSRequest(method=method, url=api_url)

    # Sign the request using Signature Version 4
    SigV4Auth(credentials, "execute-api", api_region).add_auth(aws_request)

    # Add specific headers (if provided)
    if isinstance(specific_headers, dict):
        for key, value in specific_headers.items():
            aws_request.headers[key] = value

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
    - BASETIME_ACCESS_KEY: The Basetime access key.
    - BASETIME_SECRET_KEY: The Basetime secret key.

    Parameters
    ----------
    project_name : str
        The name of the project.
    point_name : str
        The name of the measuring point.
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
        If the Basetime API request fails or if the required environment variables are not set.
    """
    # Add local time zone to dates (if not already set)
    if start_date and start_date.tzinfo is None:
        start_date = start_date.replace(tzinfo=datetime.now().astimezone().tzinfo)
    if end_date and end_date.tzinfo is None:
        end_date = end_date.replace(tzinfo=datetime.now().astimezone().tzinfo)

    # Prepare specific headers to the get-data request
    specific_headers = {
        "Project": project_name,
        "Point_ID": point_name,
    }
    if start_date:
        specific_headers["Start_Date"] = str(start_date.astimezone(timezone.utc))
    if end_date:
        specific_headers["End_Date"] = str(end_date.astimezone(timezone.utc))

    # Send the request to the Basetime API and return the response
    return _send_request_to_basetime_api(
        api_region=api_region,
        api_url=api_url,
        specific_headers=specific_headers,
        session=session,
    )


def get_projects_from_basetime_api(
    api_region: str = BASETIME_API_REGION,
    api_url: str = BASETIME_API_GET_PROJECTS_URL,
    session: requests.Session = None,
) -> dict[str, list[str]]:
    """Fetches the list of projects from the Basetime API for the authenticated user.

    Method expects that the following environment variables are set:
    - BASETIME_ACCESS_KEY: The Basetime access key.
    - BASETIME_SECRET_KEY: The Basetime secret key.

    Parameters
    ----------
    api_region : str, optional
        The API region to use. Defaults to BASETIME_API_REGION.
    api_url : str, optional
        The URL for the Basetime API get-projects endpoint. Defaults to BASETIME_API_GET_PROJECTS_URL.
    session : requests.Session, optional
        The requests session to use for the API call. If not provided, a new session will be created.

    Returns
    -------
    dict[str, list[str]]
        The JSON response containing the list of projects.
        The key is the project name and the value is a list of point names associated with that project.

    Raises
    ------
    RuntimeError
        If the Basetime API request fails or if the required environment variables are not set.
    """
    # Send the request to the Basetime API and return the response
    return _send_request_to_basetime_api(
        api_region=api_region,
        api_url=api_url,
        session=session,
    )
