from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Select, Static

from lazy_snapper.i18n import _, LANGUAGES, load_language, get_current_language
from lazy_snapper.themes import THEMES


class SettingsScreen(ModalScreen[None]):
    def compose(self) -> ComposeResult:
        lang_options = [(name, code) for code, name in LANGUAGES.items()]
        theme_options = [(name, tid) for tid, name in THEMES]
        current_lang = get_current_language()
        current_theme = self.app.theme

        yield Vertical(
            Label(_("[bold]Configuración[/bold]"), classes="dialog-title"),
            Static(_("Selecciona un idioma:")),
            Select(
                lang_options,
                prompt=_("Idioma"),
                value=current_lang,
                id="lang-select",
            ),
            Static(_("Selecciona un tema:")),
            Select(
                theme_options,
                prompt=_("Tema"),
                value=current_theme,
                id="theme-select",
            ),
            Horizontal(
                Button(_("Cerrar"), id="close-btn"),
                classes="dialog-buttons",
            ),
            classes="dialog",
        )

    def on_select_changed(self, event: Select.Changed) -> None:
        if event.select.id == "theme-select" and event.value:
            self.app.theme = str(event.value)
            self.app.persist_config()
        elif event.select.id == "lang-select" and event.value:
            lang = str(event.value)
            load_language(lang)
            self.app._config["language"] = lang
            self.app.persist_config()
            self.app.notify(
                _("[green]Idioma cambiado a {lang}[/green]").format(lang=LANGUAGES.get(lang, lang))
            )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "close-btn":
            self.dismiss()
