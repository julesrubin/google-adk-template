"""Pydantic schemas used as node inputs and outputs inside the root workflow."""

from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["math", "time", "unknown"]


class Classification(BaseModel):
    """Output of the classifier subagent."""

    category: Category = Field(
        description="Which specialist should handle the request.",
    )


class FinalResponse(BaseModel):
    """Output of the formatter node — the message returned to the user."""

    category: Category
    message: str
