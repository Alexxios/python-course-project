"""Pagination query parameters and response envelope."""

from typing import Annotated

from fastapi import Query

from api_support.schemas import Schema

Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=2147483647)]


class Page[T](Schema):
    items: list[T]
    total: int
    limit: int
    offset: int
