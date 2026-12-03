from typing import Literal

from pydantic import BaseModel, Field, FiniteFloat


class Sweep(BaseModel):
    model: Literal["rsi", "hpma", "spot_compute", "kelly_survival"]
    x_values: list[FiniteFloat] = Field(min_length=1, max_length=40)
    y_values: list[FiniteFloat] = Field(min_length=1, max_length=40)
    fixed_params: dict[str, FiniteFloat] = Field(default_factory=dict)
