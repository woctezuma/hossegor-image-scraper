import argparse
from pathlib import Path

from src.config import DATA_FOLDER
from src.workflows import run_workflow

DEFAULT_HOMEPAGE = "http://dicks-sand-bar.com"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Crawl Hossegor image and download links.",
    )
    parser.add_argument("--homepage", default=DEFAULT_HOMEPAGE)
    parser.add_argument("--data-dir", type=Path, default=DATA_FOLDER)
    args = parser.parse_args(argv)

    new_links: set[str] | None = None
    while new_links is None or new_links:
        new_links = run_workflow(args.homepage, data_dir=args.data_dir)


if __name__ == "__main__":
    main()
