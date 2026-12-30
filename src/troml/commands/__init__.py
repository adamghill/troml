from enum import Enum


class Output(str, Enum):
    """Output options for commands."""

    NEW_LINE_DELIMITED = "new-line-delimited"
    JSON = "json"
    TOML = "toml"
