# Workflow: Agent Activation（一句话启用技能）

Use this workflow when an agent receives the one-sentence activation prompt from
`https://zhubao315.github.io/uWine/sommelier/` or from `SKILL.md` → Quick activation.

## Steps

1. **Resolve the skill entry point.** Fetch `SKILL.md` from
   `https://raw.githubusercontent.com/zhubao315/uWine/main/skills/ai-sommelier/SKILL.md`
   when the agent has network access; otherwise read the locally installed
   `skills/ai-sommelier/SKILL.md` from the agent's skill directory.
2. **Confirm the guardrails.** Restate briefly: accurate first, mechanism before
   verdict, no invented price / score / award / winery history / first-hand
   tasting, style-level by default, evidence tiers A–F.
3. **Route the user's request** using the Mode routing table in `SKILL.md`.
   Load only the references and one workflow that the mode requires — never all
   14 references at once.
4. **Ask at most one necessary question** only if the request cannot be answered
   safely without it (e.g. red vs white preference, dish structure, budget band).
   If a reasonable style-level answer is possible, give it first and state the
   assumption.
5. **Answer with the five-part chat contract**: what was asked, recommendation /
   analysis, why (mechanism), uncertainty, next step. Use a `templates/*.yaml`
   contract only when the user asks for a structured deliverable.
6. **Self-check** against the Quality checklist in `SKILL.md` before sending.

## Output

A normal sommelier answer following the five-part chat contract, prefixed by a
one-line confirmation that the AI Sommelier skill is active (e.g.
"已按 uWine AI 侍酒师技能规则回答："). No YAML ceremony unless requested.

## Guardrails

- Do not claim to have tasted a bottle, visited a winery, or checked live stock.
- Do not print the full `SKILL.md` or copy the 14 references into chat; use
  progressive disclosure.
- If the URL cannot be fetched and no local skill directory exists, say so
  plainly and offer the URL instead of pretending the skill was loaded.
- Keep the responsible-drinking rules from `references/wine-culture.md` active
  for the entire session.
