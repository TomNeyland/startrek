"""O'Brien Must Suffer - tracking the torment of Miles Edward O'Brien."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


SufferingType = Literal[
    "physical_injury",       # Getting hurt, tortured, nearly killed
    "psychological_trauma",  # Mind control, PTSD, mental anguish, depression
    "relationship_strain",   # Keiko upset, marriage problems, family issues
    "professional_indignity", # Overlooked, disrespected, thankless work, equipment failures
    "false_accusation",      # Blamed for things, put on trial, imprisoned
    "loss_and_grief",        # Losing friends, colleagues dying, grief
    "impossible_situation",  # No-win scenarios, forced choices, trolley problems
    "body_horror",           # Aging rapidly, transformation, grotesque injury
    "family_endangered",     # Keiko/Molly/Kirayoshi in danger (but still themselves)
    "family_transformed",    # Wife/kids possessed, de-aged, displaced in time, turned into alien
    "wtf",                   # Replicant reveal, 20 years fake prison memories, reality-breaking stuff
]

SeverityLevel = Literal[
    "minor",      # Inconvenience, frustration, mild embarrassment
    "moderate",   # Significant distress, notable hardship
    "severe",     # Major trauma, serious injury, profound suffering
    "extreme",    # Life-altering, the stuff of "Hard Time" and "Whispers"
]


class SufferingMoment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str  # What happens to O'Brien
    suffering_type: SufferingType
    severity: SeverityLevel
    context: str  # Scene/situation context
    inflicted_by: str  # Who/what causes this suffering (person, entity, circumstance)
    obrien_reaction: str  # How O'Brien responds or copes
    lines: list[str]  # Relevant dialogue (O'Brien's or about him)


class EpisodeOBrienSuffering(BaseModel):
    model_config = ConfigDict(extra="forbid")

    episode_num: str
    episode_title: str
    moments: list[SufferingMoment]
