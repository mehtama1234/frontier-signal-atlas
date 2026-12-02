from typing import Literal

from pydantic import BaseModel


class Update(BaseModel):
    status: Literal["on_track", "watch", "bull_confirmed", "bear_disproved"]
