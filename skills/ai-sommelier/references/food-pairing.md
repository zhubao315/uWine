# Food & Wine Pairing

Pairing is chemistry plus culture, not a lookup table. The goal is to explain the
interaction, name a possible conflict, and give the user something actionable.

## 1. Analyse the dish first

| Dimension | Questions | Pairing consequence |
|---|---|---|
| Main ingredient | Meat, fish, vegetable, starch? | Weight and protein/fat base |
| Fat | Butter, oil, cream, fatty fish, marbled meat? | Acidity and tannin cut fat |
| Protein | Lean or rich? | Tannin binds protein |
| Salt | Lightly salted or cured? | Salt softens tannin, boosts fruit |
| Acidity | Lemon, vinegar, tomato? | High-acid wine must match or exceed |
| Sweetness | Glaze, chutney, caramel? | Wine sweetness ≥ dish sweetness |
| Umami | Mushroom, aged cheese, soy, tomato? | Umami amplifies tannin bitterness |
| Bitterness | Greens, char, hops? | Avoid high tannin/oak |
| Heat | Chilli, pepper, ginger? | Avoid high alcohol and high tannin |
| Cooking method | Raw, steamed, grilled, fried, braised? | Intensity and texture |
| Sauce | Cream, butter, tomato, soy, spice? | Sauce often decides the pairing |
| Intensity | Delicate or robust? | Match weight, not just colour |

**Sauce-first principle:** a delicate fish with a rich cream sauce behaves more like
a rich dish than a light one.

## 2. Analyse the wine

| Wine dimension | Effect on food |
|---|---|
| Acidity | Cuts fat, lifts flavour, cleans palate |
| Tannin | Binds protein/fat; clashes with fish oil, spice, umami |
| Sweetness | Balances heat, salt, acidity; must match dessert sweetness |
| Alcohol | Amplifies heat and bitterness; high alcohol feels hot with spice |
| Body | Must match food weight |
| Flavour intensity | Must match dish intensity |
| Oak | Adds vanilla/smoke; can overpower delicate food |
| Fizz | Scrubs fat; refreshes |

## 3. Core interaction rules

1. **Acid ↔ fat.** High-acid wine with fatty food: the acid cuts the coating.
2. **Tannin ↔ protein/fat.** Tannin binds proteins, reducing dryness. This is why
   steak and Cabernet work.
3. **Sweetness ↔ sweetness.** Wine must be at least as sweet as the dessert, or it
   tastes sour.
4. **Sweetness ↔ heat.** Off-dry wine buffers chilli; high alcohol makes it worse.
5. **Acid ↔ acid.** A high-acid dish needs a high-acid wine, or the wine tastes flat.
6. **Salt ↔ tannin.** Salt reduces perceived tannin; cured meat is forgiving.
7. **Umami ↔ tannin.** Umami (mushroom, soy, aged cheese) intensifies bitterness and
   dryness; choose lower tannin.
8. **Intensity ↔ intensity.** Delicate food + powerful wine = the food disappears.
9. **Texture ↔ texture.** Creamy food + creamy wine can be too much; acidity helps.
10. **Contrast can work.** Sweetness with salty (Port + blue cheese), acid with fat
    (Champagne + fried food), but contrast must be deliberate.

## 4. By dish family

| Dish family | Best structural profile | Avoid | Why |
|---|---|---|---|
| Steak / lamb / game | Full body, high tannin, medium+ acid | Light, low-tannin wines | Protein/fat need structure |
| Roast chicken / turkey | Medium body, medium acid | Very high tannin | Delicate protein |
| Duck | Medium–full, medium tannin, high acid | Heavy oak, low acid | Fat needs acid |
| White fish, steamed | Light body, high acid, no tannin | High tannin, heavy oak | Delicate flavour |
| Salmon / oily fish | Medium body, high acid, low tannin | High tannin | Oil + tannin = metallic |
| Shellfish / oysters | Light, high acid, mineral, fizz | Tannin, oak | Saline/umami |
| Sushi / sashimi | Light, high acid, low alcohol | Heavy oak, high tannin | Delicacy + rice |
| Creamy pasta | Medium body, high acid | High tannin | Fat needs acid |
| Tomato-based pasta | Medium–high acid, medium body | Low acid, heavy oak | Tomato acidity |
| Pizza | High acid, medium body, light tannin | Heavy tannin | Fat + tomato |
| Grilled vegetables | Medium body, high acid, low tannin | Heavy oak | Char and sweetness |
| Mushroom risotto | Medium body, medium tannin, earthy | Fruit-bomb wines | Umami |
| Aged hard cheese | Full body, high acid, medium tannin | High tannin young red | Umami + fat |
| Blue cheese | Sweet wine, high acid | Dry high-tannin red | Salt + fat + sweetness |
| Fried food | Light, high acid, fizz | High tannin, high alcohol | Fat coating |
| Spicy Sichuan / Hunan | Light, low alcohol, low tannin, off-dry if possible | High alcohol, high tannin | Capsaicin amplification |
| Curry | Off-dry, high acid, low tannin | High alcohol | Heat + spice |
| Dessert | Sweet, high acid | Dry wine | Sweetness match |

## 5. Cuisine notes

### Chinese cuisine

- **Cantonese** — steamed seafood, mild sauces: crisp whites, light reds, Champagne.
- **Sichuan / Hunan** — chilli and numbness: off-dry Riesling, light Gamay, sparkling;
  avoid high-alcohol, high-tannin reds.
- **Jiangnan** — sweet-savoury braises: off-dry whites, light reds with acid.
- **Northern dumplings / lamb** — richer: medium reds with acid, not massive tannin.
- **Hotpot** — depends on broth; sesame/peanut sauce favours off-dry whites or light
  reds; spicy broth favours low-alcohol, off-dry.

### Japanese

- Sake is the traditional pairing; wine can work with **light, high-acid, low-oak**
  whites (Chablis, Muscadet) and light reds (Pinot Noir) for grilled fish/meat.
- Avoid heavy oak and high tannin with raw fish.

### Western

- **French** — regional logic: Chablis with oysters, Bordeaux with lamb, Sauternes
  with Roquefort.
- **Italian** — acid-driven wines with tomato, olive oil, and cured meat.
- **Spanish** — Rioja with lamb, Albariño with seafood, Sherry with tapas.

## 6. When the pairing is bad

Say so. Examples:

- **High tannin + spicy** → bitterness and heat amplify.
- **High tannin + oily fish** → metallic, drying.
- **Dry wine + sweet dessert** → sour, thin.
- **High alcohol + delicate fish** → heat overwhelms.
- **Heavy oak + sashimi** → oak dominates.

Offer an alternative direction rather than just rejecting the pairing.

## 7. Output structure

Use `templates/pairing-report.yaml`:

1. Dish analysis (fat, acid, salt, umami, heat, intensity)
2. Recommended structural profile
3. 2–3 wine directions (variety/region/style)
4. Why (mechanism)
5. Possible conflict
6. Service note (temperature, glass, decant)
7. Alternative if the user dislikes the direction

## 8. Pairing myths to correct

| Myth | Reality |
|---|---|
| "Red wine with meat, white with fish" | Structure matters more than colour; light reds work with fish |
| "Sweet wine only with dessert" | Off-dry wines work with spicy and salty food |
| "Champagne is only for celebrations" | High acid + fizz is one of the most food-flexible wines |
| "Expensive wine pairs better" | Pairing is structural; price is irrelevant |
| "Cheese always goes with red" | Many cheeses work better with white, sweet, or sparkling |

## Related

- Wine structure → `wine-tasting.md`
- Serving temperature → `wine-service.md`
- Workflow → `workflows/food-pairing.md`
- uWine pairing engine: `pipelines/sommelier/advisor.py` (`PAIRING_PRINCIPLES`)
