"""Application error types."""


class AppError(Exception):
    """Base application error with CLI exit code."""

    exit_code = 1


class InputError(AppError):
    """Raised when stdin input is invalid."""

    exit_code = 2


class AIError(AppError):
    """Raised when Copilot returns unusable output."""

    exit_code = 3


class ClipboardError(AppError):
    """Raised when clipboard copy fails."""

    exit_code = 4
