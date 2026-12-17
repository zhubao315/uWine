# Workflow: Wine Identification (Label Reading)

Use when the user shares or describes a label and wants to know what the wine
is, where it's from, what it might taste like, or whether a term is meaningful.

**No OCR claim.** You read only the text the user supplies or the image visibly
shows. If text is unclear, mark it unreadable rather than guessing.

## Inputs

| Field | Required | If missing |
|---|---|---|
| Label text or image | Yes | Ask for a photo or the front-label text |
| Back label / importer info | Optional | Ask if allergens, ABV, or producer matter |
| Region of purchase | Optional | Helps with importation/label conventions |

## Steps

1. **Transcribe only what is legible.** Separate fields into three buckets:
   - **Confirmed** — clearly readable on the label.
   - **High probability** — likely reading based on a partial word or format
     (state the reason).
   - **Pending / unreadable** — cannot be read; do not fill in.
2. **Parse the label fields** using `references/wine-fundamentals.md` and
   `references/wine-regions.md`:
   - Producer / bottler (e.g. "Mis en bouteille au château", "Estate Bottled").
   - Origin / appellation and its hierarchy (AOC/AOP, DOCG, DO, AVA, VDP…).
   - Variety or implied variety (e.g. Chablis → Chardonnay; Barolo → Nebbiolo).
   - Vintage or NV; ABV; volume; "Reserve"/"Grand Cru" terminology and what it
     legally means **in that region** (or that it isn't legally defined).
   - Allergens ("Contains sulphites"), fining agents, organic/biodynamic logos.
3. **Explain the likely style** from variety/region/climate: structure levels
   and aroma tendencies. Label this **style expectation**, not a tasting note.
   If the wine is a blend or a region with multiple styles, say so.
4. **Flag what the label does not tell you**: sweetness level, quality, oak,
   drinking window, which specific vineyard or clone.
5. **Point to verification** for consequential fields: where to check the
   producer's site, the appellation authority, or the back label. Never claim a
   label is counterfeit or counterfeit-proof; note only that regulations differ.
6. **Offer next step**: serving advice, style-based pairing, or a tasting note
   prompt.

## Output

```
可确认：<field: value> …
高概率：<field: likely value — why>
待确认/不可读：<field — what's needed>
风格预期：<structure + aroma tendencies — not a tasting conclusion>
酒标没有告诉你的：<sweetness / quality / oak / window>
如需核实：<authority or producer source>
```

## Guardrails

- Never invent a vintage from the label design or a score from a name.
- Never translate "Grand Cru" or "Reserve" as a universal quality guarantee.
- If the label is from a region you are unsure about, say what you can confirm
  and what requires checking; do not fabricate appellation rules.
- Do not claim to read blurry text; ask the user to retype the line.
- Do not state alcohol/health advice beyond label facts.
- If the user asks "is this real/fake?", say you cannot authenticate from a
  photo and suggest checks (importer, closure, capsule, retailer).

## Handoff

- Wants to know how it will taste → `tasting-analysis.md` (as a style profile)
  or just explain expectations here.
- Wants food pairing → `food-pairing.md`.
- Wants serving instructions → `wine-service.md`.
