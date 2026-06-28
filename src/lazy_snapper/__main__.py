import os
import sys

from lazy_snapper.i18n import _


def main() -> None:
    if os.geteuid() != 0:
        print(_("Error: lazy-snapper necesita ejecutarse como root."), file=sys.stderr)
        sys.exit(1)

    from lazy_snapper.app import LazySnapperApp
    app = LazySnapperApp()
    app.run()


if __name__ == "__main__":
    main()
