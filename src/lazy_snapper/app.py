from __future__ import annotations

import shutil

from textual.app import App
from textual.binding import Binding

from lazy_snapper.config import load_config, save_config
from lazy_snapper.screens.main_screen import MainScreen


APP_CSS = """
Screen {
    background: $surface;
}

ModalScreen {
    align: center middle;
}

.main-horizontal {
    height: 1fr;
    margin: 0 1;
    padding: 1 0;
}

.sidebar {
    width: 35%;
    min-width: 30;
    height: 1fr;
}

#config-list {
    height: 1fr;
    border: solid $primary;
    margin-bottom: 1;
}

#config-list:focus-within {
    border: solid $secondary;
}

#snap-list {
    height: 1fr;
    border: solid $primary;
}

#snap-list:focus-within {
    border: solid $secondary;
}

#action-box {
    height: auto;
    border: solid $primary;
    margin: 0 1 1 1;
    padding: 0 1;
    align: center middle;
}

#action-box Button {
    background: transparent;
    border: none;
    padding: 0 2;
    min-width: 0;
    color: $text;
}

#action-box Button:hover {
    background: $accent;
    color: $text;
}

#sudo-warning {
    text-align: center;
    padding: 0 1;
    background: $boost;
    height: auto;
}

#header-bar {
    height: 3;
    background: $primary;
    align: center middle;
}

#header-title {
    content-align: center middle;
    text-style: bold;
    width: 1fr;
    color: $text;
}

#right-panel {
    width: 65%;
    height: 1fr;
    border: solid $primary;
    padding: 1;
}

#right-panel:focus-within {
    border: solid $secondary;
}

#right-body {
    height: 1fr;
}

.dialog {
    width: 50;
    height: auto;
    padding: 1 2;
    border: solid $primary;
    background: $surface;
}

.dialog:focus-within {
    border: solid $secondary;
}

.dialog-title {
    text-align: center;
    padding-bottom: 1;
    text-style: bold;
}

.dialog-buttons {
    align: center middle;
    padding-top: 1;
}

.dialog-buttons Button {
    margin: 0 1;
    background: transparent;
    border: none;
    padding: 0 2;
    min-width: 0;
    color: $text;
}

.dialog-buttons Button:hover {
    background: $accent;
    color: $text;
}

#diff-textarea {
    height: 1fr;
}
"""


class LazySnapperApp(App):
    TITLE = "LAZY-SNAPPER"
    CSS = APP_CSS

    BINDINGS = [
        Binding("q", "quit", "Salir", show=False),
    ]

    def __init__(self) -> None:
        self._config = {}
        self._language_changed = False
        super().__init__()

    def on_mount(self) -> None:
        self._config = load_config()
        self.theme = self._config.get("theme", "textual-dark")
        from lazy_snapper.i18n import load_language
        load_language(self._config.get("language", "es"))

        if shutil.which("snapper"):
            self.push_screen(MainScreen())
        else:
            from lazy_snapper.screens.missing_snapper_dialog import MissingSnapperDialog
            self.push_screen(MissingSnapperDialog(), self._on_snapper_check)

    def _on_snapper_check(self, result: bool) -> None:
        if result:
            self.push_screen(MainScreen())
        else:
            self.exit()

    def persist_config(self) -> None:
        self._config["theme"] = self.theme
        from lazy_snapper.i18n import get_current_language
        self._config["language"] = get_current_language()
        save_config(self._config)
