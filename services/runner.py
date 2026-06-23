import sys
import subprocess
import logging

from pathlib import Path

logger: logging.Logger = logging.getLogger(__name__)

def run_app() -> None:

    services_path: Path = Path(__file__).parent

    app_path = services_path.parent / "ui" / "recipe_app.py"
    
    if not app_path.exists:
        logger.error(f"Модуль {app_path.name} отсутвует")
        return

    command: list[str] = [sys.executable, "-m", "streamlit", "run", str(app_path)]

    logger.info(f"Попытка запуска приложения {app_path.name}")
    
    try:
        subprocess.run(command)
        logger.info("Приложение остановлено")
    except KeyboardInterrupt:
        logger.info("Приложение остановлено пользователем (Ctrl+C)")