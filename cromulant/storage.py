from __future__ import annotations

import json
import os
import tempfile
from typing import TYPE_CHECKING, Any
from pathlib import Path

from .config import Config

if TYPE_CHECKING:
    from .ants import Ant

from .args import Args
from .utils import Utils


class Storage:
    @staticmethod
    def write_json_atomic(path: Path, data: Any) -> None:
        """Write JSON via a sibling temp file and atomic replace to prevent corruption."""
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        tmp_path = Path(tmp_name)

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as file:
                json.dump(data, file)

            tmp_path.replace(path)
        except Exception:
            tmp_path.unlink(missing_ok=True)
            raise

    @staticmethod
    def get_names_path() -> Path:
        if Args.names:
            if Args.names.exists():
                return Args.names

            Utils.print(f"Warning: Names file not found at {Args.names}; using default names.")

        return Config.names_json

    @staticmethod
    def get_ants_path() -> Path:
        # Always honor an explicit --ants path even before the file exists
        if Args.ants:
            return Args.ants

        return Config.ants_json

    @staticmethod
    def get_ants() -> Any:
        try:
            path = Storage.get_ants_path()

            if not path.exists():
                return []

            with path.open(encoding="utf-8") as file:
                data = json.load(file)

            return data if isinstance(data, list) else []
        except Exception as e:
            Utils.print(str(e))
            return []

    @staticmethod
    def save_ants(ants: list[Ant]) -> None:
        objs = [ant.to_dict() for ant in ants]
        path = Storage.get_ants_path()
        Storage.write_json_atomic(path, objs)

    @staticmethod
    def get_names() -> Any:
        path = Storage.get_names_path()

        with path.open(encoding="utf-8") as file:
            return json.load(file)

    @staticmethod
    def get_settings() -> Any:
        try:
            with Config.settings_json.open(encoding="utf-8") as file:
                data = json.load(file)

            return data if isinstance(data, dict) else {}
        except Exception as e:
            Utils.print(str(e))
            return {}

    @staticmethod
    def save_settings(settings: dict[str, Any]) -> None:
        Storage.write_json_atomic(Config.settings_json, settings)

    @staticmethod
    def get_countries() -> Any:
        with Config.countries_json.open(encoding="utf-8") as file:
            return json.load(file)

    @staticmethod
    def get_manifest() -> Any:
        with Config.manifest_path.open(encoding="utf-8") as file:
            return json.load(file)

    @staticmethod
    def save_arguments(text: str) -> None:
        with Config.arguments_path.open("w", encoding="utf-8") as file:
            file.write(text)
