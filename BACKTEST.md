# Backtest v3.2 (Methode aus Video 1)

Erstellt: 01.12.2026 20:33 UTC · Regeln aus `config.json` (vorher festgeschrieben) · 1 % Risiko pro Trade · Gebühren eingerechnet

| Strategie | Bestanden | Versteckt: Trades · Schnitt · PF · Ertrag · Absturz | Üben: Schnitt | Halten (versteckt) | Zufall geschlagen | Nachbarn ok |
|---|---|---|---|---|---|---|
| breakout_tag | ❌ | 1219 · +0.02R · 1.06 · +25.7% · 22.9% | +0.03R (2675) | +77.1% / −20% | 2/10 | 4/4 |
| breakout_4h | ❌ | 384 · -0.17R · 0.75 · -49.5% · 51.9% | -0.17R (756) | -55.9% / −69% | 2/10 | 0/4 |
| breakout_1h | ❌ | 1426 · -0.36R · 0.47 · -99.5% · 99.5% | -0.34R (2764) | -55.9% / −69% | 7/10 | 0/4 |
| ruecksetzer_tag | ❌ | 705 · +0.03R · 1.07 · +19.5% · 48.1% | +0.01R (1323) | +77.1% / −20% | 1/10 | 3/4 |
| ruecksetzer_4h | ❌ | 76 · -0.13R · 0.81 · -9.8% · 20.5% | -0.17R (191) | -55.9% / −69% | 7/10 | 1/4 |
| umkehr_tag | ❌ | 181 · -0.12R · 0.8 · -21.2% · 23.3% | -0.10R (246) | +77.1% / −20% | 1/10 | 0/4 |
| umkehr_4h | ❌ | 96 · +0.02R · 1.04 · +1.4% · 17.4% | -0.10R (172) | -55.9% / −69% | 10/10 | 2/4 |
| breakout_tag_lauf | ❌ | 471 · +0.16R · 1.32 · +101.6% · 19.8% | +0.26R (990) | +77.1% / −20% | 3/10 | 4/4 |
| trend_tag | ❌ | 398 · +0.06R · 1.11 · +20.1% · 25.1% | +0.24R (914) | +77.1% / −20% | 0/10 | 2/4 |
| breakout_ktag | ✅ | 37 · +0.21R · 1.69 · +7.9% · 3.7% | +0.28R (90) | -55.9% / −69% | 9/10 | 4/4 |
| trend_ktag | ❌ | 35 · -0.21R · 0.59 · -7.2% · 7.7% | -0.17R (78) | -55.9% / −69% | 4/10 | 0/4 |

## Ehrlich in 3 Zeilen

- Den Zufall (und alle anderen Prüfungen) schlagen: **breakout_ktag**. Nur die handeln normal.
- Nicht bestanden (nur als Lern-Trades erlaubt): breakout_tag, breakout_4h, breakout_1h, ruecksetzer_tag, ruecksetzer_4h, umkehr_tag, umkehr_4h, breakout_tag_lauf, trend_tag, trend_ktag.
- Vergangenheit ≠ Zukunft. Bestanden heißt nur: wahrscheinlich kein reines Glück.

## Details pro Strategie

### breakout_tag (2016-01-04 bis 2026-11-30, versteckt ab 2023-08-23)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ✅ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ❌ max. 50 % Absturz
- ✅ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2016: 80 Tr. +13.0R · 2017: 533 Tr. +24.7R · 2018: 377 Tr. -2.6R · 2019: 438 Tr. -10.8R · 2020: 422 Tr. +56.7R · 2021: 465 Tr. +32.4R · 2022: 86 Tr. -27.7R · 2023: 396 Tr. +14.4R · 2024: 474 Tr. +9.2R · 2025: 338 Tr. +10.0R · 2026: 285 Tr. +1.1R
- Nachbarn: lookback -10: +0.03R (1288) · lookback +10: +0.01R (1174) · stop_atr -0.25: +0.04R (1266) · stop_atr +0.25: +0.04R (1195)
- Ausstiege: {'Ziel': 297, 'Stop': 1142, 'Nachzieh-Stop': 0, 'Zeit': 2455} · Zwillinge (Summe %): echt +1.09 vs Zufall [0.635, 3.665, 1.602, 2.22, 1.023, 3.17, 1.15, 3.089, 3.046, 1.766]

### breakout_4h (2021-01-01 bis 2026-11-30, versteckt ab 2025-02-20)

- ✅ mind. 20 Trades (versteckt)
- ❌ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ❌ max. 50 % Absturz
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 118 Tr. -27.5R · 2023: 241 Tr. -69.3R · 2024: 340 Tr. -34.1R · 2025: 350 Tr. -46.3R · 2026: 91 Tr. -15.6R
- Nachbarn: min_stimmen -0.2: -0.23R (542) · min_stimmen +0.2: -0.17R (308) · stop_atr -0.25: -0.21R (410) · stop_atr +0.25: -0.13R (358)
- Ausstiege: {'Ziel': 281, 'Stop': 611, 'Nachzieh-Stop': 0, 'Zeit': 248} · Zwillinge (Summe %): echt -2.68 vs Zufall [-1.69, -2.238, -0.851, -3.26, -2.647, -3.558, -1.658, -2.054, -2.394, -0.592]

### breakout_1h (2021-01-01 bis 2026-11-30, versteckt ab 2025-02-20)

- ✅ mind. 20 Trades (versteckt)
- ❌ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ❌ max. 50 % Absturz
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 424 Tr. -94.5R · 2023: 824 Tr. -279.0R · 2024: 1283 Tr. -488.5R · 2025: 1293 Tr. -474.4R · 2026: 366 Tr. -127.0R
- Nachbarn: min_stimmen -0.25: -0.39R (2021) · min_stimmen +0.25: -0.35R (989) · stop_atr -0.25: -0.45R (1498) · stop_atr +0.25: -0.30R (1377)
- Ausstiege: {'Ziel': 562, 'Stop': 1582, 'Nachzieh-Stop': 0, 'Zeit': 2046} · Zwillinge (Summe %): echt -7.06 vs Zufall [-6.964, -7.562, -6.569, -8.117, -7.619, -7.707, -8.148, -6.763, -8.405, -7.55]

### ruecksetzer_tag (2016-01-04 bis 2026-11-30, versteckt ab 2023-08-23)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ✅ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ❌ max. 50 % Absturz
- ✅ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2016: 50 Tr. +5.1R · 2017: 230 Tr. +61.5R · 2018: 184 Tr. -10.4R · 2019: 190 Tr. -3.2R · 2020: 195 Tr. -21.1R · 2021: 302 Tr. +8.6R · 2022: 71 Tr. -21.7R · 2023: 189 Tr. +16.5R · 2024: 233 Tr. +47.9R · 2025: 181 Tr. -21.9R · 2026: 203 Tr. -29.9R
- Nachbarn: rsi_max -5: +0.12R (369) · rsi_max +5: +0.00R (1100) · stop_atr -0.2: +0.03R (714) · stop_atr +0.2: +0.04R (696)
- Ausstiege: {'Ziel': 237, 'Stop': 794, 'Nachzieh-Stop': 0, 'Zeit': 997} · Zwillinge (Summe %): echt +0.07 vs Zufall [0.172, 2.067, 0.411, 0.599, 1.144, 1.102, -0.636, 1.237, 0.354, 0.523]

### ruecksetzer_4h (2021-01-01 bis 2026-11-30, versteckt ab 2025-02-20)

- ✅ mind. 20 Trades (versteckt)
- ❌ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ✅ besser als Halten (Ertrag/Absturz)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 26 Tr. -12.7R · 2023: 68 Tr. -5.0R · 2024: 85 Tr. -7.4R · 2025: 74 Tr. -13.9R · 2026: 14 Tr. -3.1R
- Nachbarn: rsi_max -5: +0.08R (9) · rsi_max +5: -0.16R (195) · stop_atr -0.2: -0.28R (77) · stop_atr +0.2: -0.07R (75)
- Ausstiege: {'Ziel': 67, 'Stop': 138, 'Nachzieh-Stop': 0, 'Zeit': 62} · Zwillinge (Summe %): echt -0.29 vs Zufall [-0.035, -0.656, -0.604, -0.372, -0.621, -1.368, -0.104, -0.07, -0.289, -0.63]

### umkehr_tag (2016-01-04 bis 2026-11-30, versteckt ab 2023-08-23)

- ✅ mind. 20 Trades (versteckt)
- ❌ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2016: 16 Tr. +2.2R · 2017: 26 Tr. +3.9R · 2018: 42 Tr. -10.1R · 2019: 34 Tr. -8.2R · 2020: 44 Tr. -13.1R · 2021: 41 Tr. +8.6R · 2022: 22 Tr. -6.5R · 2023: 57 Tr. -5.8R · 2024: 49 Tr. -12.2R · 2025: 36 Tr. +2.5R · 2026: 60 Tr. -8.2R
- Nachbarn: rsi_max -5: -0.09R (116) · rsi_max +5: -0.03R (381) · stop_atr -0.2: -0.12R (183) · stop_atr +0.2: -0.12R (176)
- Ausstiege: {'Ziel': 121, 'Stop': 210, 'Nachzieh-Stop': 0, 'Zeit': 96} · Zwillinge (Summe %): echt -0.73 vs Zufall [-0.367, 0.096, 1.021, 0.653, 0.342, 0.077, -0.905, 0.619, -0.564, -0.051]

### umkehr_4h (2021-01-01 bis 2026-11-30, versteckt ab 2025-02-20)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ✅ besser als Halten (Ertrag/Absturz)
- ✅ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 9 Tr. -4.9R · 2023: 64 Tr. +10.8R · 2024: 80 Tr. -30.1R · 2025: 86 Tr. +18.7R · 2026: 29 Tr. -10.1R
- Nachbarn: rsi_max -5: +0.41R (42) · rsi_max +5: -0.19R (197) · stop_atr -0.2: -0.11R (97) · stop_atr +0.2: +0.09R (92)
- Ausstiege: {'Ziel': 109, 'Stop': 128, 'Nachzieh-Stop': 0, 'Zeit': 31} · Zwillinge (Summe %): echt +0.50 vs Zufall [-0.318, -1.187, -0.589, -0.76, -0.657, -0.627, -0.694, -0.907, -0.485, -0.93]

### breakout_tag_lauf (2016-01-04 bis 2026-11-30, versteckt ab 2023-08-23)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ✅ versteckt mind. halb so gut wie Üben
- ✅ besser als Halten (Ertrag/Absturz)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz
- ✅ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2016: 35 Tr. +29.8R · 2017: 193 Tr. +68.2R · 2018: 154 Tr. -12.5R · 2019: 155 Tr. +61.9R · 2020: 139 Tr. +53.8R · 2021: 172 Tr. +23.7R · 2022: 53 Tr. -18.8R · 2023: 141 Tr. +55.2R · 2024: 166 Tr. +48.9R · 2025: 131 Tr. +19.5R · 2026: 122 Tr. -1.3R
- Nachbarn: lookback -15: +0.21R (494) · lookback +15: +0.16R (446) · nachzieh_atr -1: +0.04R (674) · nachzieh_atr +1: +0.28R (394)
- Ausstiege: {'Ziel': 0, 'Stop': 389, 'Nachzieh-Stop': 1045, 'Zeit': 27} · Zwillinge (Summe %): echt +2.92 vs Zufall [3.615, -0.858, 4.639, 3.796, 3.274, 3.684, 4.102, 3.129, 2.476, 1.896]

### trend_tag (2016-01-04 bis 2026-11-30, versteckt ab 2023-08-23)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2016: 28 Tr. +21.4R · 2017: 170 Tr. +110.0R · 2018: 147 Tr. +0.7R · 2019: 140 Tr. +22.4R · 2020: 167 Tr. +13.4R · 2021: 152 Tr. +39.0R · 2022: 25 Tr. -13.8R · 2023: 114 Tr. +15.2R · 2024: 169 Tr. +29.6R · 2025: 119 Tr. +16.4R · 2026: 81 Tr. -9.6R
- Nachbarn: tage -30: +0.13R (389) · tage +30: -0.03R (396) · nachzieh_atr -1: -0.01R (691) · nachzieh_atr +1: +0.10R (324)
- Ausstiege: {'Ziel': 0, 'Stop': 376, 'Nachzieh-Stop': 916, 'Zeit': 20} · Zwillinge (Summe %): echt -0.21 vs Zufall [1.543, 2.892, 5.328, 4.797, 4.706, 3.658, 4.275, 4.279, 2.226, 3.564]

### breakout_ktag (2021-01-01 bis 2026-11-30, versteckt ab 2025-02-20)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ✅ versteckt mind. halb so gut wie Üben
- ✅ besser als Halten (Ertrag/Absturz)
- ✅ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz
- ✅ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 14 Tr. +11.7R · 2023: 29 Tr. +0.7R · 2024: 44 Tr. +15.1R · 2025: 26 Tr. +1.8R · 2026: 14 Tr. +3.3R
- Nachbarn: min_stimmen -0.25: +0.33R (44) · min_stimmen +0.25: +0.19R (36) · nachzieh_atr -1: +0.35R (42) · nachzieh_atr +1: +0.60R (29)
- Ausstiege: {'Ziel': 0, 'Stop': 33, 'Nachzieh-Stop': 94, 'Zeit': 0} · Zwillinge (Summe %): echt +0.46 vs Zufall [-0.967, -0.859, -0.046, 0.544, -1.158, 0.16, -0.903, -0.605, -0.404, -0.967]

### trend_ktag (2021-01-01 bis 2026-11-30, versteckt ab 2025-02-20)

- ✅ mind. 20 Trades (versteckt)
- ❌ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 13 Tr. -7.1R · 2023: 26 Tr. +1.3R · 2024: 39 Tr. -7.6R · 2025: 20 Tr. -2.6R · 2026: 15 Tr. -4.7R
- Nachbarn: tage -20: -0.23R (27) · tage +30: -0.13R (31) · nachzieh_atr -1: -0.19R (52) · nachzieh_atr +1: -0.32R (26)
- Ausstiege: {'Ziel': 0, 'Stop': 25, 'Nachzieh-Stop': 88, 'Zeit': 0} · Zwillinge (Summe %): echt -0.67 vs Zufall [-0.785, -0.696, -0.149, 0.242, -0.744, -1.671, -0.133, 0.811, -0.123, -0.474]

## Vereinfachungen

- Jede Strategie einzeln, Trades verschiedener Werte gleichzeitig werden nacheinander verrechnet.
- Aktien-Daten mit Split-Anpassung, ohne Dividenden. Inverse ETFs (SH, PSQ, BITI) nur mit eigenen Kursen.
- Die KI-Ampel kann man nicht rückwirkend testen.
