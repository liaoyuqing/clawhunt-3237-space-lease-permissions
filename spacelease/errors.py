"""Uniform error responses so callers can assert stable machine codes."""

from fastapi import HTTPException


def forbidden(code: str = "FORBIDDEN") -> HTTPException:
    return HTTPException(status_code=403, detail={"code": code})


def not_found() -> HTTPException:
    return HTTPException(status_code=404, detail={"code": "NOT_FOUND"})


def unauthorized() -> HTTPException:
    return HTTPException(status_code=401, detail={"code": "UNAUTHENTICATED"})
