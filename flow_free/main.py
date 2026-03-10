"""main.py – Entry point for Flow Free."""

from flow_free.app import FlowFreeApp


def main() -> None:
    app = FlowFreeApp()
    app.run()


if __name__ == "__main__":
    main()
