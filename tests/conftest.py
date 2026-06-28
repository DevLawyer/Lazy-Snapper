from __future__ import annotations

import json
from unittest.mock import patch, MagicMock, PropertyMock
import pytest


@pytest.fixture
def mock_configs_json() -> str:
    return json.dumps({
        "configs": [
            {"config": "root", "subvolume": "/"},
            {"config": "home", "subvolume": "/home"},
        ]
    })


@pytest.fixture
def mock_snapshots_json() -> str:
    return json.dumps({
        "root": [
            {
                "number": 0,
                "pre-number": None,
                "post-number": None,
                "type": "single",
                "date": "",
                "user": "root",
                "description": "current",
                "cleanup": "",
                "userdata": None,
            },
            {
                "number": 1,
                "pre-number": None,
                "post-number": None,
                "type": "single",
                "date": "2026-06-25 20:08:34",
                "user": "root",
                "description": "OnAfterSnapper",
                "cleanup": "",
                "userdata": None,
            },
            {
                "number": 42,
                "pre-number": None,
                "post-number": None,
                "type": "pre",
                "date": "2024-01-01 12:00:00",
                "user": "root",
                "description": "Before update",
                "cleanup": "number",
                "userdata": "important=yes,author=test",
            },
        ]
    })


@pytest.fixture
def mock_create_output() -> str:
    return "99\n"


@pytest.fixture
def mock_sudo_success() -> MagicMock:
    return MagicMock(returncode=0, stdout="", stderr="")


@pytest.fixture
def mock_sudo_permission_error() -> MagicMock:
    return MagicMock(
        returncode=1,
        stdout="",
        stderr="Permiso denegado: necesita privilegios"
    )


@pytest.fixture
def mock_sudo_generic_error() -> MagicMock:
    return MagicMock(
        returncode=1,
        stdout="",
        stderr="something went wrong"
    )
