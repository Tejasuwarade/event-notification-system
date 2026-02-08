import signal
from core.processors import shutdown_event


def handle_shutdown(signum, frame):
    print(f"[SHUTDOWN] Signal received: {signum}")
    shutdown_event.set()


def register_shutdown_signals():
    signal.signal(signal.SIGINT, handle_shutdown)   # Ctrl + C
    signal.signal(signal.SIGTERM, handle_shutdown)  # Docker / K8s
