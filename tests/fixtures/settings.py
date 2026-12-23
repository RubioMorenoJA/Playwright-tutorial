"""Settings to use in fixtures and tests."""

from dataclasses import dataclass
from json import load, JSONDecodeError
from pathlib import Path

from tests.tools.exceptions import raise_runtime_error


def load_config() -> dict:
    try:
        with Path(Path(__file__).resolve().parents[1] / "config/config.json").open("r", encoding="utf-8") \
            as config_json:
            return load(config_json)
    except (FileNotFoundError, PermissionError, OSError, JSONDecodeError) as ex:
        raise_runtime_error(ex)


@dataclass(frozen=True)
class Credentials:
    """Class to manage user credentials."""
    username: str
    password: str


@dataclass(frozen=True)
class Settings:
    """Class to manage test settings."""
    base_url: str
    login_url: str
    credentials: Credentials

    @classmethod
    def from_config(cls, user: str) -> "Settings":
        """Method to initialize settings.

        Args:
            cls: Settings class.
            user(str): user to get credentials.
        Returns: Settings object.
        """
        config = load_config()
        try:
            return cls(
                base_url=config["base_url"],
                login_url=config["login_url"],
                credentials=Credentials(config[user]["username"], config[user]["password"]),
                )
        except (ValueError, IndexError, KeyError) as ex:
            raise_runtime_error(ex)
