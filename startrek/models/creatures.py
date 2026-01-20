from typing import Literal

from pydantic import BaseModel, ConfigDict


CreatureType = Literal[
    "animal",
    "monster",
    "parasite",
    "microorganism",
    "mythological",
    "other",
]


class Creature(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str  # "Tarcassian razor beast", "tribble", etc.
    creature_type: CreatureType
    context: str  # How/why it was mentioned in the episode
    description: str  # Any details given about the creature
    lines: list[str]  # The actual dialogue lines mentioning the creature
    is_simile: bool  # True if used in a simile/metaphor ("fierce as a targ")


class EpisodeCreatures(BaseModel):
    model_config = ConfigDict(extra="forbid")

    episode_num: str
    episode_title: str
    creatures: list[Creature]
