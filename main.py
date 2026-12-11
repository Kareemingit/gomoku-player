import argparse
import threading
import webbrowser
import uvicorn

from src.api.server import app
from src.ui.TerminalUI import main as run_terminal_ui


def open_browser(url: str):
    webbrowser.open(url)


def main():
    parser = argparse.ArgumentParser(description="Intelligent Gomoku Player Launcher")
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Run the terminal interface instead of the Web GUI.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="API host address.")
    parser.add_argument("--port", type=int, default=8000, help="API port number.")
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not open the web browser automatically.",
    )
    args = parser.parse_args()

    if args.cli:
        run_terminal_ui()
        return

    url = f"http://{args.host}:{args.port}"
    print(f"Starting Intelligent Gomoku Player at {url} ...")
    print(f"Interactive API Docs available at {url}/docs")

    if not args.no_browser:
        timer = threading.Timer(1.2, open_browser, args=[url])
        timer.daemon = True
        timer.start()

    uvicorn.run(app, host=args.host, port=args.port, reload=False)


if __name__ == "__main__":
    main()