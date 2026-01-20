from typing import Literal

from pydantic import BaseModel, ConfigDict


ViolenceType = Literal[
    "verbal_threat",
    "order_to_fire",
    "physical",
    "implied_threat",
    "intimidation",
    "ultimatum",
    "other",
]


class ViolentMoment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lines: list[str]  # Janeway's actual dialogue lines
    context: str  # Scene description - what's happening
    target: str  # Who is being threatened or attacked
    reason: str  # Why Janeway is doing this
    violence_type: ViolenceType


class EpisodeViolence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    episode_num: str
    episode_title: str
    moments: list[ViolentMoment]
