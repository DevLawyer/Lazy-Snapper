import os
import sys

from lazy_snapper.i18n import _


def main() -> None:
    if os.geteuid() != 0:
        print(
            _("[yellow]⚠ Algunas operaciones requieren sudo: usa 'sudo lzs'[/yellow]"),
            file=sys.stderr,
        )

    from lazy_snapper.app import LazySnapperApp
    app = LazySnapperApp()
    app.run()


if __name__ == "__main__":
    main()
