from __future__ import annotations

import json
from unittest.mock import patch, MagicMock

from lazy_snapper.snapper import (
    SnapperConfig,
    Snapshot,
    list_configs,
    list_snapshots,
    create_snapshot,
    delete_snapshot,
    modify_snapshot,
    get_status,
    get_diff,
    get_config,
    set_config,
    _run,
)


def _make_result(returncode: int = 0, stdout: str = "", stderr: str = "") -> MagicMock:
    r = MagicMock(returncode=returncode, stdout=stdout, stderr=stderr)
    return r


# ── list_configs ──────────────────────────────────────────

def test_list_configs_parses_correctly(mock_configs_json: str) -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0, mock_configs_json)
        configs = list_configs()
        assert len(configs) == 2
        assert configs[0] == SnapperConfig("root", "/")
        assert configs[1] == SnapperConfig("home", "/home")


def test_list_configs_empty() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0, json.dumps({"configs": []}))
        configs = list_configs()
        assert configs == []


def test_list_configs_nonzero_raises() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(1, "", "error")
        try:
            list_configs()
        except RuntimeError as e:
            assert "error" in str(e)


# ── list_snapshots ─────────────────────────────────────────

def test_list_snapshots_parses(mock_snapshots_json: str) -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0, mock_snapshots_json)
        snaps = list_snapshots("root")
        assert len(snaps) == 3
        assert snaps[0].number == 0
        assert snaps[0].description == "current"
        assert snaps[1].number == 1
        assert snaps[2].number == 42
        assert snaps[2].type == "pre"
        assert snaps[2].cleanup == "number"
        assert snaps[2].userdata == {"important": "yes", "author": "test"}


def test_list_snapshots_empty() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0, json.dumps({"root": []}))
        snaps = list_snapshots("root")
        assert snaps == []


def test_list_snapshots_sets_pre_post_null() -> None:
    data = json.dumps({"root": [
        {"number": 5, "pre-number": None, "post-number": None,
         "type": "single", "date": "", "user": "", "description": "", "cleanup": "", "userdata": None}
    ]})
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0, data)
        snaps = list_snapshots("root")
        assert snaps[0].pre_number is None
        assert snaps[0].post_number is None


# ── create_snapshot ────────────────────────────────────────

def test_create_snapshot_returns_number(mock_create_output: str) -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0, mock_create_output)
        num = create_snapshot("root", "single", "test desc", "number")
        assert num == 99
        call_args = mock_run.call_args[0][0]
        assert "-c" in call_args
        assert "root" in call_args
        assert "-t" in call_args
        assert "single" in call_args
        assert "-d" in call_args
        assert "test desc" in call_args
        assert "-c" in call_args
        assert "number" in call_args


def test_create_snapshot_no_description_no_cleanup() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0, "5\n")
        num = create_snapshot("root")
        assert num == 5
        call_args = mock_run.call_args[0][0]
        assert "-d" not in call_args
        assert "number" not in call_args


def test_create_snapshot_non_numeric_raises() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0, "not a number\n")
        try:
            create_snapshot("root")
            assert False, "should have raised"
        except RuntimeError as e:
            assert "Unexpected output" in str(e)


def test_create_snapshot_nonzero_raises() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(1, "", "create error")
        try:
            create_snapshot("root")
            assert False, "should have raised"
        except RuntimeError as e:
            assert "create error" in str(e)


# ── delete_snapshot ────────────────────────────────────────

def test_delete_snapshot_calls_snapper() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0)
        delete_snapshot("root", 99)
        call_args = mock_run.call_args[0][0]
        assert "-c" in call_args
        assert "root" in call_args
        assert "delete" in call_args
        assert "99" in call_args


# ── modify_snapshot ────────────────────────────────────────

def test_modify_snapshot_with_description() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0)
        modify_snapshot("root", 42, description="new desc")
        call_args = mock_run.call_args[0][0]
        assert "-d" in call_args
        assert "new desc" in call_args


def test_modify_snapshot_no_args() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0)
        modify_snapshot("root", 1)
        call_args = mock_run.call_args[0][0]
        assert "-d" not in call_args
        assert call_args.count("-c") == 1


# ── get_status / get_diff ──────────────────────────────────

def test_get_status_returns_output() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0, "status output")
        out = get_status("root", 1, 5)
        assert out == "status output"
        call_args = mock_run.call_args[0][0]
        assert "1..5" in call_args


def test_get_diff_returns_output() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0, "diff output")
        out = get_diff("root", 1, 5)
        assert out == "diff output"


# ── get_config / set_config ────────────────────────────────

def test_get_config_parses() -> None:
    raw = json.dumps({"config": "ALLOW_USERS=root\nALLOW_GROUPS=wheel\n"})
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0, raw)
        cfg = get_config("root")
        assert cfg == {"ALLOW_USERS": "root", "ALLOW_GROUPS": "wheel"}


def test_set_config_calls_snapper() -> None:
    with patch("lazy_snapper.snapper._run_cmd") as mock_run:
        mock_run.return_value = _make_result(0)
        set_config("root", {"KEY": "value"})
        call_args = mock_run.call_args[0][0]
        assert "KEY=value" in call_args


# ── Snapshot dataclass properties ──────────────────────────

def test_snapshot_is_pre() -> None:
    s = Snapshot(1, None, None, "pre", "", "", "", "", {})
    assert s.is_pre is True
    assert s.is_post is False
    assert s.is_single is False


def test_snapshot_is_single() -> None:
    s = Snapshot(2, None, None, "single", "", "", "", "", {})
    assert s.is_single is True
    assert s.is_pre is False
    assert s.is_post is False
