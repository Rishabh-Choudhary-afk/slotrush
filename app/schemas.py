"""The shape of the JSON that the API returns."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class ResourceOut(BaseModel):
    id: int
    name: str
    sport: str
    campus: str | None


class SlotOut(BaseModel):
    id: int
    resource_id: int
    resource_name: str
    starts_at: datetime
    opens_at: datetime
    status: Literal["free", "taken", "closed"]
