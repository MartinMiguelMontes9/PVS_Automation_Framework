"""
Logger – Sistema de logging centralizado del framework.

Crea loggers con salida a consola y a archivo simultáneamente.
Cada ejecución genera un archivo de log con timestamp.
"""

import os
import logging
from datetime import datetime
from config.config import Config


class Logger:
    """Gestiona la creación y configuración de loggers."""

    _loggers: dict = {}
    _log_file: str = None

    @classmethod
    def _ensure_dirs(cls):
        os.makedirs(Config.LOGS_DIR, exist_ok=True)

    @classmethod
    def _get_log_file(cls) -> str:
        if cls._log_file is None:
            cls._ensure_dirs()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            cls._log_file = os.path.join(
                Config.LOGS_DIR, f"test_run_{timestamp}.log"
            )
        return cls._log_file

    @classmethod
    def get_logger(cls, name: str = "automation") -> logging.Logger:
        """
        Devuelve un logger configurado. Si ya existe uno con el mismo
        nombre, lo reutiliza (evita handlers duplicados).
        """
        if name in cls._loggers:
            return cls._loggers[name]

        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, Config.LOG_LEVEL.upper(), logging.INFO))

        # Evitar duplicados si el logger ya tiene handlers
        if logger.handlers:
            cls._loggers[name] = logger
            return logger

        formatter = logging.Formatter(
            fmt="%(asctime)s │ %(levelname)-8s │ %(name)-20s │ %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # Handler: consola
        console = logging.StreamHandler()
        console.setLevel(logging.INFO)
        console.setFormatter(formatter)
        logger.addHandler(console)

        # Handler: archivo
        file_handler = logging.FileHandler(cls._get_log_file(), encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        cls._loggers[name] = logger
        return logger

    @classmethod
    def get_log_filepath(cls) -> str:
        """Devuelve la ruta del archivo de log actual."""
        return cls._get_log_file()
