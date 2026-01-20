"""O'Brien Must Suffer - the writers' unofficial policy made quantifiable."""

from ..models.obrien_suffering import EpisodeOBrienSuffering
from . import Extractor


OBRIEN_SUFFERING_PROMPT = """You are analyzing a Star Trek transcript to document significant suffering experienced by Chief Miles Edward O'Brien. The Star Trek writers had an unofficial policy: "O'Brien must suffer." Your job is to find the moments where this policy was truly enacted.

O'Brien appears as a transporter chief in TNG and as Chief of Operations on DS9. Look for him referred to as "O'Brien", "Chief", "Miles", or in dialogue/stage directions.

FOCUS ON SIGNIFICANT SUFFERING. We want the memorable stuff:

- Physical injury, torture, near-death experiences
- Psychological trauma, mind control, mental anguish, PTSD
- Being put on trial, imprisoned, falsely accused
- His family (Keiko, Molly, Kirayoshi) being endangered or harmed
- His family being transformed, possessed, or fundamentally changed - this is key!
- Serious relationship strain - real fights with Keiko, not just minor grumbling
- Grief, loss of friends or colleagues
- Impossible situations, life-or-death no-win scenarios
- Body horror - transformations, mutations, aging, cloning
- Bizarre reality-warping situations (identity crises, fake memories, alternate timelines)

SKIP THE MUNDANE. Do NOT log:
- Routine equipment frustrations or repairs
- Minor workplace annoyances (it's hot, the console is weird)
- Everyday grumbling about his job
- Small talk or casual complaints
- Him just doing his job under mild stress

The bar is: would a fan remember this as an "O'Brien must suffer" moment? If it's just him being a normal engineer having a normal day, skip it.

For each significant moment, extract:
- description: What specifically happens to O'Brien
- suffering_type: One of: physical_injury, psychological_trauma, relationship_strain, professional_indignity, false_accusation, loss_and_grief, impossible_situation, body_horror, family_endangered, family_transformed, wtf
  - Use "wtf" for truly bizarre, reality-breaking suffering
- severity: One of: moderate (significant distress), severe (major trauma), extreme (life-altering horror)
- context: What's happening in the scene
- inflicted_by: Who or what causes this suffering
- obrien_reaction: How O'Brien responds
- lines: Relevant dialogue (as a list of strings)

If O'Brien does not appear in this episode or only has mundane scenes, return an empty moments list."""

OBRIEN_SUFFERING_EXTRACTOR = Extractor(
    name="obrien-suffering",
    prompt=OBRIEN_SUFFERING_PROMPT,
    model=EpisodeOBrienSuffering,
    series=["tng", "ds9"],
)
