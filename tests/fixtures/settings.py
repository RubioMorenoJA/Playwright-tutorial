"""Settings to use in fixtures and tests."""

from dataclasses import dataclass, field
from json import load, JSONDecodeError
from pathlib import Path
from typing import Any

from tests.tools.exceptions import raise_runtime_error


def _config_path() -> Path:
    """Creates and returns the path to config file."""
    return Path(__file__).resolve().parents[1] / "config" / "config.json"


def load_config() -> dict[str, Any]:
    config_file = _config_path()
    try:
        with config_file.open("r", encoding="utf-8") as config_json:
            data = load(config_json)
    except (FileNotFoundError, PermissionError, OSError, JSONDecodeError) as ex:
        raise_runtime_error(ex)

    if not isinstance(data, dict):
        raise TypeError(f"Invalid config format in '{config_file}'.")
    return data


@dataclass(frozen=True)
class Credentials:
    """Class to manage user credentials."""
    username: str
    password: str = field(repr=False)


@dataclass(frozen=True)
class Settings:
    """Class to manage test settings."""
    user: str
    base_url: str
    login_path: str
    auth_path: str
    credentials: Credentials

    @classmethod
    def from_config(cls, user: str) -> "Settings":
        """Method to initialize settings.

        Args:
            user(str): user to get credentials.
        Returns: Settings object.
        """
        config = load_config()
        try:
            return cls(
                user=user,
                base_url=config["base_url"],
                login_path=config["login_path"],
                auth_path=config["auth_path"],
                credentials=Credentials(config[user]["username"], config[user]["password"]),
                )
        except (ValueError, IndexError, KeyError, TypeError) as ex:
            raise_runtime_error(ex)
