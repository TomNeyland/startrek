"""Simile extraction models."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


ReferentType = Literal[
    "fauna",      # animals, creatures, beasts
    "object",     # physical things
    "event",      # storms, battles, phenomena
    "person",     # named individuals, roles
    "place",      # locations
    "abstract",   # concepts, emotions
    "other",
]


class Simile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    line: str  # The full dialogue line
    speaker: str  # Who said it
    adjective: str  # The X in "as X as a Y"
    referent: str  # The Y in "as X as a Y" (e.g., "Rigelian ox")
    referent_type: ReferentType  # What kind of thing is the referent
    is_scifi: bool  # True if referent is fictional (Rigelian ox vs regular ox)


class EpisodeSimiles(BaseModel):
    model_config = ConfigDict(extra="forbid")

    episode_num: str
    episode_title: str
    series: str
    similes: list[Simile]
