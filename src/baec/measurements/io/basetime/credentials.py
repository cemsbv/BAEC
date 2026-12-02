"""Definition of the BasetimeCredentials class used to authenticate with Basetime AWS or RESTful API services."""

import getpass
import os
from os import PathLike

import pandas as pd
from pandas._typing import ReadCsvBuffer


class BasetimeCredentials:
    """Class representing Basetime credentials for AWS and RESTful API authentication."""

    def __init__(
        self,
        access_key_id: str | None = None,
        secret_access_key: str | None = None,
    ) -> None:
        """
        Credentials needs to refer to the AWS credential file given by Basetime.

        Parameters
        ----------
        access_key_id: str, optional
            The Basetime access key ID to use when creating the client.This is entirely optional, and if not provided,
            the credentials configured for the session will automatically be used. You only need to provide
            this argument if you want to override the credentials used for this specific client.
        secret_access_key: str, optional
            The Basetime secret key to use when creating the client.  Same semantics as the access_key_id above.
        """
        if access_key_id is None:
            if "BASETIME_KEY_ID" not in os.environ:
                self.aws_access_key_id = input(
                    "Authentication is needed. What is your BaseTime key ID?"
                )
            else:
                self.aws_access_key_id = os.environ["BASETIME_KEY_ID"]
        else:
            self.aws_access_key_id = access_key_id

        if secret_access_key is None:
            if "BASETIME_ACCESS_KEY" not in os.environ:
                self.aws_secret_access_key = getpass.getpass(
                    "What is your Basetime secret access key?"
                )
            else:
                self.aws_secret_access_key = os.environ["BASETIME_ACCESS_KEY"]
        else:
            self.aws_secret_access_key = secret_access_key

    @classmethod
    def from_csv(
        cls,
        filepath_or_buffer: (
            str | PathLike[str] | ReadCsvBuffer[bytes] | ReadCsvBuffer[str]
        ),
    ) -> "BasetimeCredentials":
        """
        Any valid string path is acceptable. Credentials needs to refer to the AWS credential file given by Basetime.

        Parameters
        ----------
        filepath_or_buffer: filepath_or_buffer: str | PathLike[str] | ReadCsvBuffer[bytes] | ReadCsvBuffer[str]

        Returns
        -------
        BasetimeCredentials

        Raises
        ------
        ValueError/ClientError
            If the provided credential file does not contain the correct credentials.
            If the wrong type of value is given for the credential file.
        TypeError
            If the credential file does not contain credentials.
        ValueError
            If the list of measurements is empty.
            If the measurements are not for the same project, device or object.
        IOError
            If ZBASE file cannot be parsed by Pandas
        FileNotFoundError
            If filepath_or_buffer is requested but doesn't exist.

        """
        # Read the credentials file
        try:
            dict_credentials = pd.read_csv(filepath_or_buffer).to_dict("records")[0]
        except pd.errors.ParserError as e:
            raise IOError(
                f"Errors encountered while parsing contents of the credentials file: \n {e}"
            )
        except FileNotFoundError as e:
            raise FileNotFoundError(e)
        except ValueError:
            raise ValueError(
                "Wrong type of credentials file given, str | PathLike[str] | ReadCsvBuffer[bytes] | "
                "ReadCsvBuffer[str], Any valid string path is acceptable."
            )
        return cls(
            dict_credentials["Access key ID"], dict_credentials["Secret access key"]
        )
