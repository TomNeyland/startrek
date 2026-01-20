"""Violence extraction - parameterized by character."""

from ..models.violence import EpisodeViolence
from . import Extractor


def make_violence_extractor(character: str, show: str, series: list[str]) -> Extractor:
    """Create a violence extractor for any character."""
    prompt = f"""You are analyzing a {show} transcript. Extract every instance where {character} threatens violence, orders violence, or uses physical force.

For each moment, extract:
- lines: The exact lines of dialogue from {character} (as a list of strings)
- context: What's happening in the scene
- target: Who is being threatened or attacked
- reason: Why {character} is doing this
- violence_type: One of: verbal_threat, order_to_fire, physical, implied_threat, intimidation, ultimatum, other

Be thorough - include subtle threats and intimidation, not just overt violence. Include orders to fire weapons, threats to destroy ships, physical confrontations, and intimidating ultimatums.

If there are no instances of violence or threats in this episode, return an empty moments list."""

    return Extractor(
        name=f"{character.lower().replace(' ', '-')}-violence",
        prompt=prompt,
        model=EpisodeViolence,
        series=series,
    )
