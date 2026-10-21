"""
Logging configuration for CampusAI backend.
Provides standardized formatting and log levels across all modules.
"""

import logging
import sys


def setup_logging(level: int = logging.INFO) -> None:
    """
    Purpose : Configure global root logger with formatted standard output.
    Inputs  : level (int): Logging level (default logging.INFO).
    Returns : None.
    Raises  : None.
    """
    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    if not root_logger.handlers:
        root_logger.addHandler(handler)


def get_logger(name: str) -> logging.Logger:
    """
    Purpose : Get or create a namespaced logger instance.
    Inputs  : name (str): Component or module name.
    Returns : logging.Logger instance.
    Raises  : None.
    """
    return logging.getLogger(name)

