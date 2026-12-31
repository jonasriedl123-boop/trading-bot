# Backtest v5 (Methode aus Video 1)

Erstellt: 31.12.2026 14:07 UTC · Regeln aus `config.json` (vorher festgeschrieben) · 1 % Risiko pro Trade · Gebühren eingerechnet

| Strategie | Bestanden | Versteckt: Trades · Schnitt · PF | Depot versteckt: pro Jahr · Absturz · Trades/Jahr · Treffer | Üben: Schnitt | Halten (versteckt) | Zufall geschlagen | Nachbarn ok |
|---|---|---|---|---|---|---|---|
| breakout_tag | ❌ | 1268 · +0.04R · 1.11 | +4.7% · 10.5% · 269 · 51% | +0.03R (2865) | +78.2% / −20% | 10/10 | 4/4 |
| breakout_4h | ❌ | 372 · -0.16R · 0.77 | -17.8% · 29.7% · 210 · 38% | -0.18R (768) | -51.1% / −75% | 0/10 | 0/4 |
| breakout_1h | ❌ | 1377 · -0.35R · 0.48 | -61.3% · 79.4% · 660 · 44% | -0.35R (2813) | -50.3% / −75% | 0/10 | 0/4 |
| ruecksetzer_tag | ❌ | 719 · +0.03R · 1.06 | +2.6% · 19.9% · 177 · 48% | +0.03R (1409) | +78.2% / −20% | 4/10 | 4/4 |
| ruecksetzer_4h | ❌ | 74 · -0.10R · 0.84 | -2.6% · 11.0% · 46 · 42% | -0.18R (193) | -51.1% / −75% | 0/10 | 1/4 |
| umkehr_tag | ❌ | 176 · -0.13R · 0.79 | -4.6% · 14.9% · 52 · 40% | -0.05R (253) | +78.2% / −20% | 0/10 | 0/4 |
| umkehr_4h | ❌ | 80 · +0.00R · 1.0 | -1.6% · 9.3% · 47 · 51% | -0.08R (188) | -51.1% / −75% | 10/10 | 2/4 |
| breakout_tag_lauf | ❌ | 487 · +0.20R · 1.4 | +2.1% · 11.0% · 82 · 35% | +0.25R (1054) | +78.2% / −20% | 4/10 | 4/4 |
| trend_tag | ❌ | 423 · +0.07R · 1.13 | -1.2% · 15.1% · 82 · 32% | +0.28R (964) | +78.2% / −20% | 0/10 | 4/4 |
| breakout_ktag | ❌ | 37 · +0.21R · 1.69 | +3.2% · 5.3% · 23 · 59% | +0.28R (90) | -52.3% / −75% | 7/10 | 4/4 |
| trend_ktag | ❌ | 35 · -0.21R · 0.59 | -2.2% · 5.4% · 24 · 35% | -0.17R (78) | -52.3% / −75% | 7/10 | 0/4 |
| rsi2_tag | ❌ | 11488 · +0.03R · 1.2 | +4.3% · 4.7% · 294 · 65% | +31892736.19R (22281) | +78.2% / −20% | 9/10 | 4/4 |

## Ehrlich in 3 Zeilen

- **Keine** Strategie besteht alle Prüfungen. Mit Geld handeln dann nur Strategien in `freigegeben` (v4: rsi2_tag), solange dieser Backtest nicht klar dagegen ist (Schnitt ≤ 0 oder < 6/10 Zufall).
- Nicht bestanden (handeln nur, wenn in `freigegeben`): breakout_tag, breakout_4h, breakout_1h, ruecksetzer_tag, ruecksetzer_4h, umkehr_tag, umkehr_4h, breakout_tag_lauf, trend_tag, breakout_ktag, trend_ktag, rsi2_tag.
- Vergangenheit ≠ Zukunft. Bestanden heißt nur: wahrscheinlich kein reines Glück.

## Details pro Strategie

### breakout_tag (2016-01-04 bis 2026-12-30, versteckt ab 2023-09-13)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ✅ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz, Depot)
- ✅ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz (Depot)
- ✅ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2016: 86 Tr. +15.6R · 2017: 566 Tr. +27.3R · 2018: 410 Tr. -3.8R · 2019: 470 Tr. -4.8R · 2020: 442 Tr. +57.7R · 2021: 482 Tr. +23.3R · 2022: 106 Tr. -31.8R · 2023: 411 Tr. +20.4R · 2024: 495 Tr. +13.9R · 2025: 354 Tr. +11.3R · 2026: 311 Tr. +11.3R
- Nachbarn: lookback -10: +0.05R (1336) · lookback +10: +0.04R (1224) · stop_atr -0.25: +0.06R (1316) · stop_atr +0.25: +0.05R (1242)
- Ausstiege: {'Ziel': 312, 'Stop': 1215, 'Nachzieh-Stop': 0, 'Zeit': 2606, 'Regel': 0} · Zwillinge (Summe %): echt +2.05 vs Zufall [-0.041, 0.002, 0.942, 0.02, 0.522, 0.335, 1.829, 0.049, 0.59, -0.137]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2016: +3.7% · 2017: +13.1% · 2018: +7.0% · 2019: +4.0% · 2020: +13.2% · 2021: +11.7% · 2022: -11.1% · 2023: +2.3%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2023: +3.5% · 2024: +13.0% · 2025: -5.0% · 2026: +4.8%

### breakout_4h (2021-01-01 bis 2026-12-30, versteckt ab 2025-03-13)

- ✅ mind. 20 Trades (versteckt)
- ❌ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz, Depot)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ❌ max. 50 % Absturz (Depot)
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 118 Tr. -27.5R · 2023: 241 Tr. -69.3R · 2024: 340 Tr. -34.1R · 2025: 350 Tr. -46.3R · 2026: 91 Tr. -15.6R
- Nachbarn: min_stimmen -0.2: -0.22R (518) · min_stimmen +0.2: -0.16R (301) · stop_atr -0.25: -0.19R (397) · stop_atr +0.25: -0.11R (346)
- Ausstiege: {'Ziel': 281, 'Stop': 611, 'Nachzieh-Stop': 0, 'Zeit': 248, 'Regel': 0} · Zwillinge (Summe %): echt -2.22 vs Zufall [-0.225, -0.402, -1.292, -0.204, -0.405, -1.137, -1.203, -0.739, -0.246, -0.215]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2021: -12.9% · 2022: +0.0% · 2023: -29.9% · 2024: -17.1% · 2025: -1.3%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2025: -23.3% · 2026: -5.5%

### breakout_1h (2021-01-01 bis 2026-12-30, versteckt ab 2025-03-13)

- ✅ mind. 20 Trades (versteckt)
- ❌ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz, Depot)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ❌ max. 50 % Absturz (Depot)
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 424 Tr. -94.5R · 2023: 824 Tr. -279.0R · 2024: 1283 Tr. -488.5R · 2025: 1293 Tr. -474.4R · 2026: 366 Tr. -127.0R
- Nachbarn: min_stimmen -0.25: -0.39R (1929) · min_stimmen +0.25: -0.35R (955) · stop_atr -0.25: -0.44R (1448) · stop_atr +0.25: -0.30R (1328)
- Ausstiege: {'Ziel': 562, 'Stop': 1582, 'Nachzieh-Stop': 0, 'Zeit': 2046, 'Regel': 0} · Zwillinge (Summe %): echt -6.46 vs Zufall [-5.932, -5.974, -5.671, -5.675, -5.222, -5.881, -5.377, -5.811, -5.109, -5.318]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2021: -38.4% · 2022: +0.0% · 2023: -66.2% · 2024: -75.8% · 2025: -19.7%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2025: -71.1% · 2026: -28.2%

### ruecksetzer_tag (2016-01-04 bis 2026-12-30, versteckt ab 2023-09-13)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ✅ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz, Depot)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz (Depot)
- ✅ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2016: 57 Tr. +7.0R · 2017: 235 Tr. +64.2R · 2018: 197 Tr. -6.3R · 2019: 207 Tr. -0.8R · 2020: 193 Tr. -20.9R · 2021: 307 Tr. +10.6R · 2022: 76 Tr. -17.1R · 2023: 214 Tr. +18.5R · 2024: 241 Tr. +47.7R · 2025: 182 Tr. -14.1R · 2026: 219 Tr. -26.4R
- Nachbarn: rsi_max -5: +0.11R (378) · rsi_max +5: +0.01R (1130) · stop_atr -0.2: +0.03R (727) · stop_atr +0.2: +0.04R (709)
- Ausstiege: {'Ziel': 255, 'Stop': 819, 'Nachzieh-Stop': 0, 'Zeit': 1054, 'Regel': 0} · Zwillinge (Summe %): echt -0.23 vs Zufall [2.58, -0.415, -0.396, 1.201, 0.003, 1.875, 1.806, -1.048, -0.314, 1.362]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2016: +0.4% · 2017: +15.6% · 2018: +3.2% · 2019: -1.4% · 2020: -6.4% · 2021: -5.5% · 2022: -9.3% · 2023: +1.3%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2023: +2.5% · 2024: +26.3% · 2025: -6.6% · 2026: -10.0%

### ruecksetzer_4h (2021-01-01 bis 2026-12-30, versteckt ab 2025-03-13)

- ✅ mind. 20 Trades (versteckt)
- ❌ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ✅ besser als Halten (Ertrag/Absturz, Depot)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz (Depot)
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 26 Tr. -12.7R · 2023: 68 Tr. -5.0R · 2024: 85 Tr. -7.4R · 2025: 74 Tr. -13.9R · 2026: 14 Tr. -3.1R
- Nachbarn: rsi_max -5: +0.08R (9) · rsi_max +5: -0.14R (189) · stop_atr -0.2: -0.25R (75) · stop_atr +0.2: -0.05R (73)
- Ausstiege: {'Ziel': 67, 'Stop': 138, 'Nachzieh-Stop': 0, 'Zeit': 62, 'Regel': 0} · Zwillinge (Summe %): echt -0.23 vs Zufall [0.039, -0.151, 0.312, -0.15, 0.099, 0.04, 0.262, -0.217, 0.02, -0.017]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2021: -6.0% · 2022: +0.0% · 2023: -2.6% · 2024: -3.8% · 2025: -4.6%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2025: -2.4% · 2026: -1.6%

### umkehr_tag (2016-01-04 bis 2026-12-30, versteckt ab 2023-09-13)

- ✅ mind. 20 Trades (versteckt)
- ❌ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz, Depot)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz (Depot)
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2016: 15 Tr. +3.2R · 2017: 23 Tr. +3.2R · 2018: 47 Tr. -11.6R · 2019: 32 Tr. -3.5R · 2020: 43 Tr. -12.1R · 2021: 42 Tr. +6.5R · 2022: 26 Tr. -0.3R · 2023: 57 Tr. -4.5R · 2024: 47 Tr. -10.0R · 2025: 36 Tr. +2.5R · 2026: 61 Tr. -9.1R
- Nachbarn: rsi_max -5: -0.06R (115) · rsi_max +5: -0.05R (360) · stop_atr -0.2: -0.11R (178) · stop_atr +0.2: -0.11R (170)
- Ausstiege: {'Ziel': 120, 'Stop': 203, 'Nachzieh-Stop': 0, 'Zeit': 106, 'Regel': 0} · Zwillinge (Summe %): echt -0.69 vs Zufall [0.082, -0.039, -0.042, -0.283, 0.29, 0.431, 0.655, 0.994, 0.81, 0.118]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2016: +1.8% · 2017: +1.5% · 2018: -9.1% · 2019: -2.6% · 2020: -2.5% · 2021: +3.1% · 2022: -1.3% · 2023: +1.0%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2023: -4.2% · 2024: -5.3% · 2025: +1.1% · 2026: -5.4%

### umkehr_4h (2021-01-01 bis 2026-12-30, versteckt ab 2025-03-13)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ✅ besser als Halten (Ertrag/Absturz, Depot)
- ✅ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz (Depot)
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 9 Tr. -4.9R · 2023: 64 Tr. +10.8R · 2024: 80 Tr. -30.1R · 2025: 86 Tr. +18.7R · 2026: 29 Tr. -10.1R
- Nachbarn: rsi_max -5: +0.47R (31) · rsi_max +5: -0.23R (178) · stop_atr -0.2: -0.15R (81) · stop_atr +0.2: +0.04R (78)
- Ausstiege: {'Ziel': 109, 'Stop': 128, 'Nachzieh-Stop': 0, 'Zeit': 31, 'Regel': 0} · Zwillinge (Summe %): echt +0.31 vs Zufall [0.074, 0.138, 0.112, 0.032, 0.069, 0.213, 0.181, 0.046, 0.306, -0.175]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2021: -1.9% · 2022: +0.0% · 2023: +5.0% · 2024: -13.6% · 2025: +4.1%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2025: +2.0% · 2026: -5.1%

### breakout_tag_lauf (2016-01-04 bis 2026-12-30, versteckt ab 2023-09-13)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ✅ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz, Depot)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz (Depot)
- ✅ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2016: 36 Tr. +27.6R · 2017: 200 Tr. +85.6R · 2018: 165 Tr. -9.3R · 2019: 161 Tr. +71.7R · 2020: 145 Tr. +53.9R · 2021: 179 Tr. +23.1R · 2022: 64 Tr. -25.9R · 2023: 148 Tr. +60.3R · 2024: 170 Tr. +49.3R · 2025: 138 Tr. +22.8R · 2026: 135 Tr. +0.8R
- Nachbarn: lookback -15: +0.24R (515) · lookback +15: +0.20R (462) · nachzieh_atr -1: +0.06R (695) · nachzieh_atr +1: +0.31R (414)
- Ausstiege: {'Ziel': 0, 'Stop': 426, 'Nachzieh-Stop': 1086, 'Zeit': 29, 'Regel': 0} · Zwillinge (Summe %): echt +3.77 vs Zufall [6.79, 2.56, 2.57, 4.505, 3.504, 7.128, 5.66, 5.115, -0.626, 5.605]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2016: +8.2% · 2017: +19.9% · 2018: +2.4% · 2019: +12.7% · 2020: +8.9% · 2021: +7.5% · 2022: -10.3% · 2023: +7.2%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2023: +0.5% · 2024: +16.0% · 2025: -6.1% · 2026: -2.2%

### trend_tag (2016-01-04 bis 2026-12-30, versteckt ab 2023-09-13)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz, Depot)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz (Depot)
- ✅ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2016: 29 Tr. +21.5R · 2017: 178 Tr. +143.5R · 2018: 149 Tr. +4.4R · 2019: 148 Tr. +29.7R · 2020: 175 Tr. +11.7R · 2021: 159 Tr. +43.7R · 2022: 32 Tr. -13.9R · 2023: 116 Tr. +13.8R · 2024: 181 Tr. +32.6R · 2025: 126 Tr. +22.7R · 2026: 94 Tr. -13.8R
- Nachbarn: tage -30: +0.10R (429) · tage +30: +0.01R (417) · nachzieh_atr -1: +0.01R (726) · nachzieh_atr +1: +0.17R (330)
- Ausstiege: {'Ziel': 0, 'Stop': 387, 'Nachzieh-Stop': 978, 'Zeit': 22, 'Regel': 0} · Zwillinge (Summe %): echt -0.03 vs Zufall [4.94, 1.121, 5.998, 1.572, 1.912, 2.195, 4.909, 0.872, 2.351, 2.34]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2016: +9.0% · 2017: +15.8% · 2018: -1.0% · 2019: +12.5% · 2020: +7.8% · 2021: +27.8% · 2022: -7.5% · 2023: +8.1%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2023: -9.1% · 2024: +7.3% · 2025: +4.3% · 2026: -5.7%

### breakout_ktag (2021-01-01 bis 2026-12-30, versteckt ab 2025-03-13)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ✅ versteckt mind. halb so gut wie Üben
- ✅ besser als Halten (Ertrag/Absturz, Depot)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz (Depot)
- ✅ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 14 Tr. +11.7R · 2023: 29 Tr. +0.7R · 2024: 44 Tr. +15.1R · 2025: 26 Tr. +1.8R · 2026: 14 Tr. +3.3R
- Nachbarn: min_stimmen -0.25: +0.36R (43) · min_stimmen +0.25: +0.19R (36) · nachzieh_atr -1: +0.35R (42) · nachzieh_atr +1: +0.60R (29)
- Ausstiege: {'Ziel': 0, 'Stop': 33, 'Nachzieh-Stop': 94, 'Zeit': 0, 'Regel': 0} · Zwillinge (Summe %): echt +0.46 vs Zufall [0.127, 0.266, 0.74, 0.284, 0.3, -0.813, 1.118, 0.498, 0.368, -0.076]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2021: +5.8% · 2022: +0.0% · 2023: +0.2% · 2024: +3.5% · 2025: -1.4%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2025: +2.7% · 2026: +1.9%

### trend_ktag (2021-01-01 bis 2026-12-30, versteckt ab 2025-03-13)

- ✅ mind. 20 Trades (versteckt)
- ❌ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ✅ besser als Halten (Ertrag/Absturz, Depot)
- ❌ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz (Depot)
- ❌ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2021: 13 Tr. -7.1R · 2023: 26 Tr. +1.3R · 2024: 39 Tr. -7.6R · 2025: 20 Tr. -2.6R · 2026: 15 Tr. -4.7R
- Nachbarn: tage -20: -0.23R (27) · tage +30: -0.13R (31) · nachzieh_atr -1: -0.19R (52) · nachzieh_atr +1: -0.32R (26)
- Ausstiege: {'Ziel': 0, 'Stop': 25, 'Nachzieh-Stop': 88, 'Zeit': 0, 'Regel': 0} · Zwillinge (Summe %): echt -0.67 vs Zufall [-0.918, 0.378, 0.034, -1.398, -0.952, -1.249, -0.793, -0.944, -0.662, -0.814]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2021: -3.6% · 2022: +0.0% · 2023: +1.6% · 2024: -4.4% · 2025: +0.4%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2025: -1.3% · 2026: -1.8%

### rsi2_tag (2016-01-04 bis 2026-12-30, versteckt ab 2023-09-13)

- ✅ mind. 20 Trades (versteckt)
- ✅ Gewinn nach Gebühren (versteckt)
- ❌ versteckt mind. halb so gut wie Üben
- ❌ besser als Halten (Ertrag/Absturz, Depot)
- ✅ besser als Zufall (≥ 8 von 10 Zwillingen)
- ✅ max. 50 % Absturz (Depot)
- ✅ Nachbar-Einstellungen gehen auch (≥ 3 von 4)
- Jahre: 2016: 641 Tr. +51.2R · 2017: 4284 Tr. +243.8R · 2018: 2891 Tr. -417.3R · 2019: 3553 Tr. -3197517173.5R · 2020: 3120 Tr. +713799572200.9R · 2021: 5247 Tr. +210.1R · 2022: 447 Tr. -97.3R · 2023: 2663 Tr. +108.8R · 2024: 4932 Tr. +69.0R · 2025: 3151 Tr. +161.9R · 2026: 2840 Tr. +128.7R
- Nachbarn: rsi_max -5: +0.03R (7914) · rsi_max +5: +0.03R (14758) · stop_atr -0.5: +0.03R (11732) · stop_atr +0.5: +0.03R (11355)
- Ausstiege: {'Ziel': 0, 'Stop': 3165, 'Nachzieh-Stop': 0, 'Zeit': 340, 'Regel': 30264} · Zwillinge (Summe %): echt +32.70 vs Zufall [21.476, 32.35, 21.792, 24.56, 25.046, 31.245, 28.175, 29.723, 33.678, 28.908]
- Depot Ueben (max. 6 Positionen, 0.5% Risiko): 2016: +0.7% · 2017: +14.1% · 2018: -5.1% · 2019: +1.3% · 2020: +7.7% · 2021: +10.1% · 2022: -5.8% · 2023: +4.2%
- Depot Versteckt (max. 6 Positionen, 0.5% Risiko): 2023: +2.5% · 2024: +9.9% · 2025: +1.7% · 2026: +0.1%

## Vereinfachungen

- Jede Strategie einzeln. „Schnitt R“ = alle Signale; „Depot“ = so, wie der Bot handelt (max. 6 Positionen, 0,5 % Risiko, beste Signale zuerst, Bargeld begrenzt, Absturz mit Tages-Schlusskursen).
- Aktien-Daten mit Split-Anpassung, ohne Dividenden. Inverse ETFs (SH, PSQ, BITI) nur mit eigenen Kursen.
- Die KI-Ampel kann man nicht rückwirkend testen.
