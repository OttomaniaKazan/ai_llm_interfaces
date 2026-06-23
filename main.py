import logging
from pathlib import Path

from services.runner import run_app

def main() -> None:

    log_path: Path = Path(__file__).parent / "app.log"

    logging.basicConfig(
        level=logging.INFO, 
        filename=str(log_path), 
        filemode="a", 
        format="%(name)s %(asctime)s %(levelname)s %(message)s",
        encoding="utf-8",
        )

    run_app()

if __name__ == "__main__":
    main()