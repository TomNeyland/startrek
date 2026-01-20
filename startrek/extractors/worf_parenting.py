"""Worf: Worst Dad in the Quadrant - documenting Klingon parenting failures."""

from ..models.worf_parenting import EpisodeWorfParenting
from . import Extractor


WORF_PARENTING_PROMPT = """You are analyzing a Star Trek transcript to document Worf's failures as a father and role model.

Background: Worf is a Klingon raised by humans. He had a son, Alexander, with K'Ehleyr (who was killed). Worf:
- Didn't know Alexander existed for years
- Sent Alexander to live with his human parents (the Rozhenkos) because he couldn't handle fatherhood
- Constantly expresses disappointment that Alexander isn't a "true warrior"
- Prioritizes honor and duty over his son
- Alexander grows up so damaged that as an adult he TIME TRAVELS back to try to fix his younger self
- Alexander at one point joins a terrorist cult - that's the kind of kid Worf raised
- Worf himself joins a terrorist group on Risa because he thinks the Federation is too soft

Look for ANY of these:

DIRECT PARENTING FAILURES (with Alexander):
- Sending Alexander away or abandoning him
- Expressing disappointment in Alexander
- Being embarrassed by Alexander
- Forcing impossible Klingon warrior expectations on him
- Being harsh, critical, or cold
- Failing to emotionally connect
- Other characters calling out Worf's bad parenting

BAD ROLE MODEL BEHAVIOR (even without Alexander present):
- Worf being violent, brutal, or bloodthirsty in ways a kid shouldn't see
- Worf prioritizing honor/revenge over people's lives
- Worf making terrible decisions that show poor judgment
- Worf being emotionally unavailable or repressed
- Worf's toxic masculinity or warrior obsession
- Worf killing people in dishonorable ways then claiming honor
- Worf's hypocrisy about Klingon values
- Basically anything where you'd say "imagine if Alexander saw this"

CONSEQUENCES OF BAD PARENTING:
- Alexander struggling, acting out, or failing
- Alexander joining cults, making bad choices
- Alexander expressing pain about his father
- Adult Alexander being so messed up he time travels to fix himself

For each moment, extract:
- description: What happens
- fail_type: One of: abandonment, disappointment, prioritizing_honor, emotional_neglect, impossible_expectations, embarrassment, denial, harsh_criticism, cultural_pressure, absence, bad_role_model
- severity: One of: mild, moderate, severe, devastating
- context: What's happening in the scene
- alexander_reaction: How Alexander responds (or "not present" if he's not in the scene)
- worf_justification: How Worf justifies his behavior (honor, duty, "it is the Klingon way", etc.)
- lines: Relevant dialogue

If Worf doesn't appear or there are no relevant moments, return an empty moments list."""

WORF_PARENTING_EXTRACTOR = Extractor(
    name="worf-parenting",
    prompt=WORF_PARENTING_PROMPT,
    model=EpisodeWorfParenting,
    series=["tng", "ds9"],
)
