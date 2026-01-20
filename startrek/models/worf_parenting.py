"""Worf: Worst Dad in the Quadrant - tracking the failures of Klingon parenting."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


ParentingFailType = Literal[
    "abandonment",           # Sending Alexander away, not being present
    "disappointment",        # Expressing disappointment in Alexander
    "prioritizing_honor",    # Choosing duty/honor over his son
    "emotional_neglect",     # Failing to connect emotionally
    "impossible_expectations", # Demanding Alexander be a warrior he's not
    "embarrassment",         # Being embarrassed by Alexander
    "denial",                # Denying the relationship or avoiding responsibility
    "harsh_criticism",       # Being overly critical or cruel
    "cultural_pressure",     # Forcing Klingon ways on a kid raised human
    "absence",               # Just not being there
    "bad_role_model",        # Behavior that's terrible example for a kid (terrorism, brutality, hypocrisy)
]

SeverityLevel = Literal[
    "mild",       # Minor disappointment, small slight
    "moderate",   # Significant parenting failure
    "severe",     # Major abandonment or emotional damage
    "devastating", # The kind of thing that makes your kid time travel to fix himself
]


class ParentingMoment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str  # What Worf does or fails to do
    fail_type: ParentingFailType
    severity: SeverityLevel
    context: str  # Scene/situation context
    alexander_reaction: str  # How Alexander responds (if present)
    worf_justification: str  # How Worf justifies it (honor, duty, etc.)
    lines: list[str]  # Relevant dialogue


class EpisodeWorfParenting(BaseModel):
    model_config = ConfigDict(extra="forbid")

    episode_num: str
    episode_title: str
    moments: list[ParentingMoment]
