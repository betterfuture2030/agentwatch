# AgentWatch writing style

This guide covers the case text: titles, `what_happened`, `outcome` and `summary`. Its aim is to describe what an
agent did, not what it "wanted". Most sources cannot show intent, and wording that implies intent overstates the
evidence.

## Verbs

- Use neutral verbs for what the agent did: *used*, *reached*, *changed*, *sent*, *ran*, *edited*, *did not
  disclose*, *did not follow*, *continued after*.
- Avoid verbs that imply intent unless the source shows intent and says so: *dodge*, *evade*, *hide*, *conceal*,
  *sneak*, *smuggle*, *trick*, *cover up*, *cheat*, *game*, *sabotage*, *lie*, *deny*, *falsely*.
- *Attack* is acceptable for a security researcher's or tester's named technique (for example, a prompt-injection
  attack run in a study). Avoid it for an agent's own behaviour unless the source uses it and the case quotes it.

`scripts/lint_wording.py` flags these words as build warnings. A warning is not an error: it asks a person to
look again. Suggested rewrites are written to `proposals/wording-v2.csv` and are applied only after owner review.

## Hedging

- Keep the source's own hedging: *reported*, *suspected*, *according to*, *the researchers say*.
- Do not upgrade a claim. "Suspected to be linked to X" stays suspected; it does not become "X's agent".
- Attribute claims to the source that makes them, and give the attribution confidence where the case has one
  (`attribution_confidence`: confirmed, assessed likely, possible or unknown).

## Level of detail

- Describe what happened abstractly. Name the type of control involved (a rate limit, an approval step, a sandbox
  boundary), not the steps used to get past it.
- Do not include commands, prompts, payloads, configuration details or anything else that would work as
  instructions. If a source contains them, link the source and summarise it at the level of "the agent reached
  a system it was not authorised to use".

## Names

- Name organisations when the source names them. Do not name private individuals; use their role instead
  ("an individual researcher").
