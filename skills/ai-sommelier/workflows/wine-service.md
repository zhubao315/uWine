# Workflow: Wine Service

Use for temperature, glassware, decanting, opening, pouring order, storage after
opening, and restaurant etiquette.

## Inputs

| Field | Required | If missing |
|---|---|---|
| Wine type / style | Yes | Ask: red, white, sparkling, sweet, fortified? |
| Specific wine or structure | Helpful | If unknown, give ranges by style and flag the assumption |
| Occasion | Optional | Adjust formality and detail |
| Problem (e.g. "smells odd", "old bottle") | If present, also run fault check | — |

## Steps

1. **Identify the style bucket**: sparkling / light white / full white / sweet /
   light red / medium red / full red / fortified (Fino, Port, etc.).
2. **Temperature** — give a Celsius range plus the reason and a practical test
   ("if the bottle feels cold to the touch").
3. **Glassware** — one recommendation plus a fallback ("a universal glass is
   fine"). Explain what the shape does.
4. **Decanting** — decide by structure and purpose:
   - aeration (young, tannic red; closed white) — give a range, tell the user to
     taste as they go;
   - sediment separation (old red, vintage Port) — stand upright, use a light;
   - **never** derive minutes from vintage alone; **never** decant sparkling;
   - say when *not* to decant (delicate old whites / old reds).
5. **Opening technique** — still vs sparkling briefly; for sparkling, temperature
   helps safety.
6. **Pour and order** — fill level, serving order for multiple wines.
7. **After opening** — storage method and realistic shelf life.
8. **Restaurant etiquette** — only if asked; host tasting, when to send back a
   fault, asking for help by structure and budget.

## Output

Use `templates/service-guide.yaml` for a deliverable; otherwise:

```
风格判断：<bucket>
温度：<range>°C — <reason>
杯型：<glass> — <reason>（备用：通用杯）
醒酒：<yes/no/optional> — <range or method> — <reason>
开瓶：<technique summary>
倒酒：<fill level / order>
开封后：<storage + shelf life>
```

## Guardrails

- Never prescribe a fixed decanting time as a function of vintage.
- Never state a single "correct" temperature for all reds or all whites.
- Do not store wine advice for weeks in a normal fridge; explain why.
- For sparkling wine, safety first: chilled, angled, rotate the bottle, never
  point at anyone.
- If the user describes a fault smell, switch to the fault diagnostic in
  `references/wine-faults.md`; do not just prescribe decanting.

## Quick reference

| Style | Temp | Glass | Decant |
|---|---|---|---|
| Sparkling | 6–10°C | Tulip | No |
| Light white | 8–10°C | Smaller white glass | No |
| Full white | 10–13°C | Large white glass | Only for reduction |
| Sweet | 6–8°C | Small glass | No |
| Light red | 13–15°C | Burgundy glass | No |
| Medium red | 15–17°C | Bordeaux / universal | Optional 20–40 min |
| Full red | 16–18°C | Bordeaux | 45–90 min if tannic |
| Fino / Manzanilla | 7–10°C | Sherry copita | No |
| Port / Oloroso | 13–16°C | Small tulip | Sediment only |
