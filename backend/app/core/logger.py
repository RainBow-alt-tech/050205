import logging
import sys
from typing import Optional
from datetime import datetime
from pathlib import Path


def setup_logger(
    name: str = "app",
    log_level: str = "INFO",
    log_format: Optional[str] = None,
    log_file: Optional[str] = None
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))
    
    if not log_format:
        log_format = (
            "%(asctime)s | %(levelname)-8s | %(name)s | "
            "%(filename)s:%(lineno)d | %(message)s"
        )
    
    formatter = logging.Formatter(
        log_format,
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(getattr(logging, log_level.upper()))
    logger.addHandler(console_handler)
    
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        file_handler.setLevel(getattr(logging, log_level.upper()))
        logger.addHandler(file_handler)
    
    return logger


class LoggerMixin:
    @property
    def logger(self) -> logging.Logger:
        if not hasattr(self, "_logger"):
            self._logger = logging.getLogger(
                f"{self.__class__.__module__}.{self.__class__.__name__}"
            )
        return self._logger


def log_request(
    logger: logging.Logger,
    method: str,
    path: str,
    status_code: int,
    duration_ms: float,
    user_id: Optional[int] = None,
    extra: Optional[dict] = None
):
    log_data = {
        "method": method,
        "path": path,
        "status_code": status_code,
        "duration_ms": round(duration_ms, 2),
        "user_id": user_id
    }
    if extra:
        log_data.update(extra)
    
    message = f"{method} {path} | Status: {status_code} | Duration: {duration_ms:.2f}ms"
    if user_id:
        message += f" | User: {user_id}"
    
    if status_code >= 500:
        logger.error(message, extra=log_data)
    elif status_code >= 400:
        logger.warning(message, extra=log_data)
    else:
        logger.info(message, extra=log_data)


def log_operation(
    logger: logging.Logger,
    operation: str,
    resource_type: str,
    resource_id: Optional[int] = None,
    user_id: Optional[int] = None,
    success: bool = True,
    message: str = "",
    extra: Optional[dict] = None
):
    log_data = {
        "operation": operation,
        "resource_type": resource_type,
        "resource_id": resource_id,
        "user_id": user_id,
        "success": success
    }
    if extra:
        log_data.update(extra)
    
    status = "SUCCESS" if success else "FAILED"
    log_message = f"[{status}] {operation} {resource_type}"
    if resource_id:
        log_message += f" (ID: {resource_id})"
    if user_id:
        log_message += f" | User: {user_id}"
    if message:
        log_message += f" | {message}"
    
    if success:
        logger.info(log_message, extra=log_data)
    else:
        logger.error(log_message, extra=log_data)
