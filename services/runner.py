import sys
import subprocess
import logging

from pathlib import Path

from services.logging_config import setup_logging

def run_app() -> None:

    setup_logging()

    logger: logging.Logger = logging.getLogger(__name__)

    services_path: Path = Path(__file__).parent

    app_path = services_path.parent / "ui" / "recipe_app.py"
    
    if not app_path.exists():
        logger.error(f"Модуль {app_path.name} отсутствует")
        return

    command: list[str] = [sys.executable, "-m", "streamlit", "run", str(app_path)]

    logger.info(f"Попытка запуска приложения {app_path.name}")

    process = subprocess.Popen(command)
    
    try:
        process.wait()
        logger.info("Приложение остановлено")
    except KeyboardInterrupt:
        logger.info("Приложение остановлено пользователем (Ctrl+C)")
        process.terminate()
        process.wait()