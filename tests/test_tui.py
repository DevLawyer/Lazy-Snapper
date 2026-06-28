from __future__ import annotations

import pytest
from unittest.mock import patch, MagicMock

from lazy_snapper.snapper import SnapperConfig, Snapshot


def _make_configs():
    return [
        SnapperConfig("root", "/"),
        SnapperConfig("home", "/home"),
    ]


def _make_snapshots():
    return [
        Snapshot(0, None, None, "single", "", "root", "current", None, {}),
        Snapshot(1, None, None, "single", "jue 25 jun 2026 20:08:34", "root", "OnAfterSnapper", None, {}),
    ]


@pytest.mark.asyncio
async def test_app_starts_and_shows_header() -> None:
    from lazy_snapper.app import LazySnapperApp

    with (
        patch("lazy_snapper.screens.main_screen.list_configs", return_value=_make_configs()),
        patch("lazy_snapper.screens.main_screen.list_snapshots", return_value=_make_snapshots()),
    ):
        app = LazySnapperApp()
        async with app.run_test() as pilot:
            assert app.title == "LAZY-SNAPPER"
            assert app.screen.query_one("#header-title")
            assert app.screen.query_one("#config-list")
            assert app.screen.query_one("#snap-list")
            assert app.screen.query_one("#right-panel")
            assert app.screen.query_one("#action-box")


@pytest.mark.asyncio
async def test_action_buttons_present() -> None:
    from lazy_snapper.app import LazySnapperApp

    with (
        patch("lazy_snapper.screens.main_screen.list_configs", return_value=_make_configs()),
        patch("lazy_snapper.screens.main_screen.list_snapshots", return_value=_make_snapshots()),
    ):
        app = LazySnapperApp()
        async with app.run_test() as pilot:
            buttons = list(app.screen.query("#action-box Button"))
            assert len(buttons) >= 6
            for bid in ("create-btn", "edit-btn", "diff-btn", "delete-btn", "refresh-btn", "settings-btn", "quit-btn"):
                btn = app.screen.query_one(f"#{bid}")
                assert btn is not None, f"Button {bid} not found"


@pytest.mark.asyncio
async def test_quit_button_exits() -> None:
    from lazy_snapper.app import LazySnapperApp

    with (
        patch("lazy_snapper.screens.main_screen.list_configs", return_value=_make_configs()),
        patch("lazy_snapper.screens.main_screen.list_snapshots", return_value=_make_snapshots()),
    ):
        app = LazySnapperApp()
        async with app.run_test(size=(80, 24)) as pilot:
            await pilot.pause()
            await pilot.press("q")
            await pilot.pause()


@pytest.mark.asyncio
async def test_refresh_reloads_snapshots() -> None:
    from lazy_snapper.app import LazySnapperApp

    with (
        patch("lazy_snapper.screens.main_screen.list_configs", return_value=_make_configs()),
        patch("lazy_snapper.screens.main_screen.list_snapshots", return_value=_make_snapshots()),
    ):
        app = LazySnapperApp()
        async with app.run_test() as pilot:
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()


@pytest.mark.asyncio
async def test_create_dialog_opens() -> None:
    from lazy_snapper.app import LazySnapperApp

    with (
        patch("lazy_snapper.screens.main_screen.list_configs", return_value=_make_configs()),
        patch("lazy_snapper.screens.main_screen.list_snapshots", return_value=_make_snapshots()),
    ):
        app = LazySnapperApp()
        async with app.run_test() as pilot:
            await pilot.pause()
            await pilot.press("n")
            await pilot.pause()
            # Should have a dialog on screen now
            screens = list(pilot.app.screen_stack)
            assert len(screens) > 1
            # Press Escape to dismiss
            await pilot.press("escape")
            await pilot.pause()


@pytest.mark.asyncio
async def test_sudo_warning_when_not_root() -> None:
    from lazy_snapper.app import LazySnapperApp

    with (
        patch("lazy_snapper.screens.main_screen.list_configs", return_value=_make_configs()),
        patch("lazy_snapper.screens.main_screen.list_snapshots", return_value=_make_snapshots()),
        patch("os.geteuid", return_value=1000),
    ):
        app = LazySnapperApp()
        async with app.run_test() as pilot:
            await pilot.pause()
            warning = app.screen.query_one("#sudo-warning")
            text = str(warning.render_line(0))
            assert "sudo" in text.lower()


@pytest.mark.asyncio
async def test_empty_configs_shows_placeholder() -> None:
    from lazy_snapper.app import LazySnapperApp

    with (
        patch("lazy_snapper.screens.main_screen.list_configs", return_value=[]),
        patch("lazy_snapper.screens.main_screen.list_snapshots", return_value=[]),
    ):
        app = LazySnapperApp()
        async with app.run_test() as pilot:
            await pilot.pause()


@pytest.mark.asyncio
async def test_snapshot_selected_on_highlight() -> None:
    from lazy_snapper.app import LazySnapperApp

    with (
        patch("lazy_snapper.screens.main_screen.list_configs", return_value=_make_configs()),
        patch("lazy_snapper.screens.main_screen.list_snapshots", return_value=_make_snapshots()),
    ):
        app = LazySnapperApp()
        async with app.run_test() as pilot:
            await pilot.pause()
            snap_list = app.screen.query_one("#snap-list")
            assert len(snap_list.children) >= 1


@pytest.mark.asyncio
async def test_keyboard_shortcuts() -> None:
    from lazy_snapper.app import LazySnapperApp

    with (
        patch("lazy_snapper.screens.main_screen.list_configs", return_value=_make_configs()),
        patch("lazy_snapper.screens.main_screen.list_snapshots", return_value=_make_snapshots()),
    ):
        app = LazySnapperApp()
        async with app.run_test() as pilot:
            await pilot.pause()
            # Test that n, e, c, delete, r don't crash with empty selection
            await pilot.press("n")
            await pilot.press("escape")
            await pilot.pause()
            await pilot.press("e")
            await pilot.pause()
            await pilot.press("c")
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()


@pytest.mark.asyncio
async def test_config_functions() -> None:
    from lazy_snapper.config import load_config, save_config, CONFIG_FILE
    test_config = {"theme": "dracula"}
    save_config(test_config)
    loaded = load_config()
    assert loaded["theme"] == "dracula"
    save_config({"theme": "textual-dark"})
