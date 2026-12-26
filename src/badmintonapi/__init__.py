"""The official Python client for the Badminton API (https://badmintonapi.com).

Badminton since 1899: results with game scores, live scores, draws, players, head to head, world rankings and points.

>>> from badmintonapi import Client
>>> badminton = Client("...")
>>> for match in badminton.results.yesterday().items():
...     print(match["side1"]["name"], match["games"], match["side2"]["name"])
"""

from ._client import BASE_URL, AsyncClient, Client
from ._errors import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    BadmintonAPIError,
    UpgradeRequiredError,
    ValidationError,
)
from ._response import AsyncResponse, RateLimit, Response
from ._version import __version__

__all__ = [
    "Client",
    "AsyncClient",
    "Response",
    "AsyncResponse",
    "RateLimit",
    "BASE_URL",
    "BadmintonAPIError",
    "ConnectionError",
    "APIError",
    "AuthenticationError",
    "UpgradeRequiredError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "QuotaExceededError",
    "ServerError",
    "__version__",
]
