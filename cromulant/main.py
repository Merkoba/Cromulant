from __future__ import annotations

import os
import sys
import fcntl
import tempfile
import platform
from pathlib import Path

if platform.system() == "Linux" and os.environ.get("QT_QPA_PLATFORM") != "offscreen":
    os.environ["QT_QPA_PLATFORM"] = "xcb"

from .config import Config
from .utils import Utils
from .ants import Ants
from .window import Window
from .game import Game
from .settings import Settings
from .filter import Filter
from .args import Args


def main() -> None:
    Config.prepare()
    Args.prepare()

    if Args.argdoc:
        Args.make_argdoc()
        sys.exit(0)

    program = Args.program or Config.program
    title = Args.title or Config.title
    pid = f"{program}.pid"
    pid_file = Path(tempfile.gettempdir(), pid)

    # Open without truncating so a second launch does not wipe the active PID file
    fp = pid_file.open("a+", encoding="utf-8")

    try:
        fcntl.lockf(fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fp.close()
        Utils.print(f"{title} is already running.")
        sys.exit(0)

    # Create singleton
    fp.seek(0)
    fp.truncate()
    fp.write(str(os.getpid()))
    fp.flush()

    Utils.prepare()
    Window.prepare()
    Settings.prepare()
    Filter.prepare()
    Ants.prepare()
    Game.prepare()
    Game.start_loop()
    Game.started = True
    Window.start()


if __name__ == "__main__":
    main()
