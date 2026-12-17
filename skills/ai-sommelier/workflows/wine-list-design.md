# Workflow: Wine List Design

Use when the user is building a restaurant/event wine list, a tasting flight, or
a multi-course pairing. This is a design task, not a single recommendation.

## Inputs

| Field | Required | If missing |
|---|---|---|
| Menu / cuisine style | Yes | Ask for the menu or its dominant flavours |
| Number of wines / courses | Yes | Ask: "How many wines are you planning?" |
| Budget / price tier | Optional | Design by tiers (entry / mid / premium) without inventing prices |
| Occasion | Optional | Wedding, tasting class, restaurant opening, home dinner |
| Guests / dietary constraints | Optional | Include non-alcoholic and low-alcohol options |

## Steps

1. **Map the menu by structure**, not country: group dishes by dominant fat,
   acid, heat, umami, sweetness, and weight. Identify 3–5 "structural zones"
   (e.g. light & crisp, rich & creamy, red meat, spicy, sweet).
2. **Design the list architecture:**
   - by the glass (BTG) core — 4–6 wines covering the zones;
   - by the bottle — 2–3 tiers, with at least one reliable value option per tier;
   - sparkling, sweet, non-alcoholic — at least one each.
3. **Propose wines by variety/region/style** (no invented prices/stock) and
   link each to its structural zone with a one-line "why".
4. **Check pairings against the menu** including likely conflicts. Mark wines
   that are flexible across multiple dishes (most useful for BTG).
5. **Flight order** for tastings: dry before sweet, light before full, young
   before old, white before red (unless deliberately reversed), sparkling first,
   with water and bread as resets.
6. **Operational notes**: glassware count, decanting needs, storage by the glass
   (vacuum / inert gas / freshness), staff briefing lines, and how to describe a
   wine in 10 words.
7. **Responsibility**: include ABV on the list, a non-alcoholic section, and
   training on refusing service to intoxicated or under-age guests.
8. **Validate prices and availability separately** — tell the user that price,
   stock, and legal rules must be confirmed with suppliers/authorities.

## Output

```
菜单结构分区：<zone → dishes → structural need>
酒单骨架：
  起泡：<direction> — <why>
  轻白：<direction> — <why>
  浓白：<direction> — <why>
  轻红：<direction> — <why>
  饱满红：<direction> — <why>
  甜 / 加强：<direction> — <why>
  无酒精：<direction>
按杯核心 4–6 款：<list with zone coverage>
杯卖保存与侍酒：<notes>
培训要点 / 备选替代：<notes>
```

## Guardrails

- No invented bottle names, vintages, prices, or availability.
- Do not recommend only one region or only natural wine; balance the list.
- Respect local alcohol licensing rules and never suggest strategies that
  encourage over-consumption.
- Include at least one non-alcoholic option; it is part of the design, not an
  afterthought.
- If the user provides real prices, do the maths carefully and say what is
  estimated vs given.
