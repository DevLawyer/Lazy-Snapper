from __future__ import annotations

from textual.widgets import ListView, ListItem, Static

from lazy_snapper.snapper import SnapperConfig


class ConfigItem(ListItem):
    def __init__(self, config: SnapperConfig, **kwargs) -> None:
        self.config = config
        super().__init__(
            Static(f"[bold]{config.name}[/bold]  [dim]{config.subvolume}[/dim]"),
            **kwargs,
        )


class ConfigList(ListView):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.border_title = ""

    def load_configs(self, configs: list[SnapperConfig]) -> None:
        self.clear()
        for cfg in configs:
            self.append(ConfigItem(cfg))
        if configs:
            self.index = 0

    @property
    def selected_config(self) -> SnapperConfig | None:
        if self.index is not None and 0 <= self.index < len(self.children):
            item = self.children[self.index]
            if isinstance(item, ConfigItem):
                return item.config
        return None
