from typing import Literal

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    task_description: str = Field(..., min_length=1, description="Employee task text")


class PredictResponse(BaseModel):
    priority: Literal["high", "low"]
