from __future__ import annotations

import json
import shutil
import subprocess
import shlex
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Snapshot:
    number: int
    pre_number: Optional[int]
    post_number: Optional[int]
    type: str
    date: Optional[str]
    user: Optional[str]
    description: str
    cleanup: Optional[str]
    userdata: dict[str, str] = field(default_factory=dict)

    @property
    def is_pre(self) -> bool:
        return self.type == "pre"

    @property
    def is_post(self) -> bool:
        return self.type == "post"

    @property
    def is_single(self) -> bool:
        return self.type == "single"


@dataclass
class SnapperConfig:
    name: str
    subvolume: str


def _resolve_snapper() -> str:
    path = shutil.which("snapper")
    if not path:
        raise RuntimeError("snapper command not found in PATH")
    return path


def _run_cmd(cmd: list[str], timeout: int) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        raise RuntimeError(f"Command not found: {cmd[0]}")
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"Command timed out: {shlex.join(cmd)}")


def _run(
    args: list[str],
    timeout: int = 30,
) -> subprocess.CompletedProcess:
    base = _resolve_snapper()
    result = _run_cmd([base] + args, timeout)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())
    return result


def list_configs() -> list[SnapperConfig]:
    result = _run(
        ["--machine-readable", "json", "list-configs"],
    )
    data = json.loads(result.stdout)
    return [
        SnapperConfig(name=c["config"], subvolume=c["subvolume"])
        for c in data.get("configs", [])
    ]


def list_snapshots(config: str) -> list[Snapshot]:
    result = _run(
        ["-c", config, "--machine-readable", "json", "list"],
    )
    data = json.loads(result.stdout)
    snapshots = []
    for s in data.get(config, []):
        userdata_raw = s.get("userdata") or ""
        userdata: dict[str, str] = {}
        if userdata_raw:
            for pair in userdata_raw.split(","):
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    userdata[k.strip()] = v.strip()

        pre_raw = s.get("pre-number")
        post_raw = s.get("post-number")

        snapshots.append(
            Snapshot(
                number=int(s["number"]),
                pre_number=int(pre_raw) if pre_raw else None,
                post_number=int(post_raw) if post_raw else None,
                type=s["type"],
                date=s.get("date") or None,
                user=s.get("user") or None,
                description=s.get("description", ""),
                cleanup=s.get("cleanup") or None,
                userdata=userdata,
            )
        )
    return snapshots


def create_snapshot(
    config: str,
    snapshot_type: str = "single",
    description: str = "",
    cleanup: str = "",
) -> int:
    args = ["-c", config, "create", "-t", snapshot_type, "-p"]
    if description:
        args.extend(["-d", description])
    if cleanup:
        args.extend(["-c", cleanup])
    result = _run(args)
    try:
        return int(result.stdout.strip())
    except ValueError:
        raise RuntimeError(f"Unexpected output from snapper: {result.stdout.strip()}")


def delete_snapshot(
    config: str,
    number: int,
) -> None:
    _run(
        ["-c", config, "delete", str(number)],
    )


def modify_snapshot(
    config: str,
    number: int,
    description: str | None = None,
    cleanup: str | None = None,
) -> None:
    args = ["-c", config, "modify", str(number)]
    if description is not None:
        args.extend(["-d", description])
    if cleanup is not None:
        args.extend(["-c", cleanup])
    _run(args)


def get_status(
    config: str,
    num1: int,
    num2: int,
) -> str:
    result = _run(
        ["-c", config, "status", f"{num1}..{num2}"],
    )
    return result.stdout


def get_diff(
    config: str,
    num1: int,
    num2: int,
) -> str:
    args = ["-c", config, "diff", f"{num1}..{num2}"]
    result = _run(args)
    return result.stdout


def get_config(config: str) -> dict[str, str]:
    result = _run(
        ["-c", config, "--machine-readable", "json", "get-config"],
    )
    data = json.loads(result.stdout)
    raw = data.get("config", "")
    settings: dict[str, str] = {}
    for line in raw.split("\n"):
        line = line.strip()
        if "=" in line:
            k, v = line.split("=", 1)
            settings[k.strip()] = v.strip()
    return settings


def set_config(
    config: str,
    settings: dict[str, str],
) -> None:
    args = ["-c", config, "set-config"]
    for k, v in settings.items():
        args.append(f"{k}={v}")
    _run(args)
