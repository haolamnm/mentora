"""Uniform API errors: ``{"detail": {"code": ..., "message": ...}}``."""

from typing import NoReturn

from fastapi import HTTPException


def fail(status: int, code: str, message: str) -> NoReturn:
    raise HTTPException(status, {"code": code, "message": message})
