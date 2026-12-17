# Wine Storage & Cellar

Storage is simple physics: stable temperature, darkness, stillness, humidity, and
clean air. Most wine is damaged by heat and fluctuation, not by time.

## 1. Conditions

| Factor | Target | Failure mode |
|---|---|---|
| Temperature | 10–15°C, stable | Heat speeds ageing; swings push wine past the cork |
| Humidity | 60–80% | Dry corks crack and let air in |
| Light | Dark | UV causes lightstrike (wet wool, cabbage notes) |
| Vibration | Minimal | Disturbs sediment, can accelerate reactions |
| Odour | Neutral | Wine absorbs nearby smells |
| Position | Horizontal for cork closures | Cork dries if upright |

**Stability beats the exact number.** A constant 16°C is better than cycling
between 8°C and 22°C.

## 2. Short-term vs long-term

- **Short-term (weeks)** — a cool cupboard, basement, or wine fridge is fine.
- **Long-term (years)** — dedicated storage or a professional cellar.
- **Kitchen fridge** — too cold and dry for long-term; fine for a few days after
  opening.
- **Garage / shed** — usually too hot and variable.

## 3. Bottle position

- **Cork** — horizontal to keep the cork moist.
- **Screw cap** — position does not matter for the closure, but horizontal saves
  space and limits sediment disturbance.
- **Sparkling** — store upright or horizontal; pressure keeps the cork sealed.

## 4. Drinking windows

A drinking window is an estimate, not a guarantee. It depends on:

- Acidity and tannin (preservatives)
- Concentration and fruit
- Alcohol and pH
- Closure (cork vs screw cap)
- Storage history
- Bottle size (larger formats age more slowly)

Do not give a precise window without producer or critic data. Say "likely" and
explain the reasoning.

## 5. When to drink

| Wine type | Typical window |
|---|---|
| Light white, rosé | 1–3 years |
| Crisp aromatic white | 2–5 years |
| Full white (Chardonnay) | 3–8 years |
| Light red (Gamay, Pinot) | 2–5 years |
| Structured red (Cabernet, Syrah) | 5–15+ years |
| Sweet botrytis | 10–30+ years |
| Vintage Port | 20–50+ years |
| Non-vintage sparkling | 1–3 years (freshness) |
| Vintage Champagne | 5–15+ years |

These are broad tendencies. A specific bottle can fall outside them.

## 6. Cellar records

Keep it simple. Record:

- Producer, cuvée, vintage, region, variety
- Quantity and bottle size
- Purchase date and source
- Price (only if the user provides it — never invent)
- Storage location
- Drinking window (estimated, with reasoning)
- Tasting notes and dates opened

uWine's web cellar stores records in the browser (localStorage) and never uploads
them. Export to JSON for backup.

## 7. Shipping and travel

- Heat is the enemy; avoid leaving bottles in a car or courier warehouse.
- Check airline and customs rules before travelling with wine.
- Allow bottles to rest upright for a few days after travel before opening
  (especially older reds with sediment).

## 8. Signs of poor storage

| Sign | Possible cause |
|---|---|
| Wine pushed up the neck / seepage | Heat or freezing |
| Browned white, bricked young red | Oxidation / heat |
| Wet cardboard smell | TCA (cork taint), not storage |
| Cloudiness with off-smell | Microbial spoilage |
| Dry, crumbly cork | Low humidity |

## 9. Common storage myths

1. **"All wine improves with age."** Most wine is made to be drunk young.
2. **"A wine fridge is only for collectors."** Anyone buying more than a few bottles
   benefits from stable temperature.
3. **"Basements are always ideal."** Only if they are dry, dark, and stable.
4. **"Lying bottles down matters for screw caps."** Not for the closure; it matters
   for space and sediment.
5. **"Vibration is harmless."** It is probably minor for most wine, but avoid
   continuous vibration for long-term storage.

## Related

- Service → `wine-service.md`
- Faults → `wine-faults.md`
- uWine cellar UI: `/sommelier/` → 我的酒窖 (local only)
