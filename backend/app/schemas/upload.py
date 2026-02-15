"""
Pydantic request/response schemas for file upload operations.
"""

from typing import Any, Optional

from pydantic import BaseModel


class UploadResponse(BaseModel):
    """Response after successfully uploading and parsing a file."""

    message: str
    filename: str
    columns: list[str]
    row_count: int
    sheets: Optional[list[str]] = None
    selected_sheet: Optional[str] = None
    preview: list[dict[str, Any]] = []


class DataResponse(BaseModel):
    """Response for retrieving currently uploaded data info."""

    filename: str
    columns: list[str]
    row_count: int
    sheets: Optional[list[str]] = None
    selected_sheet: Optional[str] = None
    preview: list[dict[str, Any]] = []
