"""Pydantic schemas used as node inputs and outputs inside the root workflow."""

from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["math", "time", "unknown"]


class Classification(BaseModel):
    """Output of the classifier subagent."""

    category: Category = Field(
        description="Which specialist should handle the request.",
    )


class SpecialistRequest(BaseModel):
    """Input of the specialist subagents (built by the dispatcher)."""

    request: str = Field(description="The user's original request, verbatim.")


class SpecialistResponse(BaseModel):
    """Output of every specialist branch (and of the apology node)."""

    answer: str = Field(description="The final, user-facing answer.")
