"""File logger: voiceclip.log next to app.py (keeps the last ~1 MB)."""
import logging
from logging.handlers import RotatingFileHandler

from .settings import ROOT

LOG_PATH = ROOT / "voiceclip.log"

log = logging.getLogger("voiceclip")
if not log.handlers:
    log.setLevel(logging.DEBUG)
    _h = RotatingFileHandler(LOG_PATH, maxBytes=1_000_000, backupCount=1, encoding="utf-8")
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(threadName)s: %(message)s"))
    log.addHandler(_h)
    _c = logging.StreamHandler()
    _c.setFormatter(logging.Formatter("%(asctime)s %(levelname)s: %(message)s"))
    log.addHandler(_c)

CRASH_PATH = ROOT / "voiceclip-crash.log"
_crash_file = None


def install_crash_handlers():
    """The app runs under pythonw (no console), so an uncaught error would kill it
    silently. Route every uncaught error, in any thread, into voiceclip.log, and let
    faulthandler write native crashes (segfaults, hangs on exit) to voiceclip-crash.log."""
    import faulthandler
    import sys
    import threading

    global _crash_file

    def _hook(exc_type, exc, tb):
        log.critical("UNCAUGHT ERROR - app may stop", exc_info=(exc_type, exc, tb))

    def _thread_hook(args):
        if args.exc_type is SystemExit:
            return
        log.critical("UNCAUGHT ERROR in thread %s", getattr(args.thread, "name", "?"),
                     exc_info=(args.exc_type, args.exc_value, args.exc_traceback))

    sys.excepthook = _hook
    threading.excepthook = _thread_hook
    try:
        _crash_file = open(CRASH_PATH, "a", encoding="utf-8")
        faulthandler.enable(file=_crash_file, all_threads=True)
    except Exception:
        log.exception("could not enable faulthandler")
