import argparse
import threading
import webbrowser

try:
    from src.api.server import app
except ImportError:
    app = None


def open_browser(url: str):
    webbrowser.open(url)


def main():
    parser = argparse.ArgumentParser(description="Intelligent Gomoku Player Launcher")
    parser.add_argument(
        "--web",
        action="store_true",
        help="Run the FastAPI + Web GUI interface in the browser.",
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Run the terminal interface instead of the desktop GUI.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Web API host address.")
    parser.add_argument("--port", type=int, default=8000, help="Web API port number.")
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not open the web browser automatically in --web mode.",
    )
    args = parser.parse_args()

    if args.cli:
        from src.ui.TerminalUI import main as run_terminal_ui
        run_terminal_ui()
        return

    if args.web:
        import uvicorn

        if app is None:
            raise RuntimeError("FastAPI app is not available. Install requirements first.")

        url = f"http://{args.host}:{args.port}"
        print(f"Starting Intelligent Gomoku Player Web GUI at {url} ...")
        print(f"Interactive API Docs available at {url}/docs")

        if not args.no_browser:
            timer = threading.Timer(1.2, open_browser, args=[url])
            timer.daemon = True
            timer.start()

        uvicorn.run(app, host=args.host, port=args.port, reload=False)
        return

    from src.ui.TkinterUI import run_tkinter_gui
    run_tkinter_gui()


if __name__ == "__main__":
    main()