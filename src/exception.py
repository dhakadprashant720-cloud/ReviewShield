import sys

from src.logger import logger


def error_message_detail(error, error_detail=sys) -> str:
    _, _, exc_tb = error_detail.exc_info()
    if exc_tb is None:
        return str(error)
    return f"Error in [{exc_tb.tb_frame.f_code.co_filename}] line [{exc_tb.tb_lineno}]: {error}"


class CustomException(Exception):
    """Exception that carries the file name and line number where it was raised."""

    def __init__(self, error_message, error_detail=sys):
        super().__init__(error_message)
        self.error_message = error_message_detail(error_message, error_detail)
        logger.error(self.error_message)

    def __str__(self) -> str:
        return self.error_message
