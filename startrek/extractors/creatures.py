"""Creature/animal extraction."""

from ..models.creatures import EpisodeCreatures
from . import Extractor


CREATURES_PROMPT = """You are analyzing a Star Trek transcript. Extract every mention of animals, creatures, monsters, beasts, or alien life forms.

Focus on FAUNA - not sentient species like Vulcans, Klingons, or Borg. Do NOT include plants, vegetables, or fungi.

Extract:
- Pets and animals (cats, dogs, tribbles)
- Monsters and beasts (Tarcassian razor beast)
- Parasites and microorganisms
- Mythological creatures referenced

For each creature, extract:
- name: The creature's name (e.g., "Tarcassian razor beast", "tribble", "targ")
- creature_type: One of: animal, monster, parasite, microorganism, mythological, other
- context: How/why it was mentioned in the episode (1-2 sentences)
- description: Any details given about the creature
- lines: The exact dialogue lines where the creature is mentioned (copy verbatim from transcript)
- is_simile: True if the creature is used in a simile, metaphor, or comparison (e.g., "as fierce as a targ", "like a Klingon targ")

Include both real Earth animals mentioned and fictional alien creatures.

If no creatures are mentioned in this episode, return an empty creatures list."""


CREATURES_EXTRACTOR = Extractor(
    name="creatures",
    prompt=CREATURES_PROMPT,
    model=EpisodeCreatures,
    series=["tos", "tng", "ds9", "voyager"],
)
