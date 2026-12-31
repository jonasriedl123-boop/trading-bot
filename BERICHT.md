# Bericht – Trading-Bot v3.6

Stand: **31.12.2026 03:27** Wien · Paper-Konto · automatisch geschrieben

| | Wert |
|---|---|
| Konto | **481,93 $** (-3.6% seit Start 26.11.2026) |
| Ziel (+50 % in 1 Monat, sehr hoch) | 749,85 $ |
| Bitcoin halten | -16.3% |
| S&P 500 (SPY) halten | +1.8% |
| Markt-Filter | Bitcoin über 200-Tage-Schnitt: False · SPY: False |
| KI-Ampel | keine gültige |
| Bot | an |

## Offene Positionen

| Wert | Strategie | Einstieg | Stop | Ziel | seit |
|---|---|---|---|---|---|
| MA | trend_tag (Lern) | 653,55 | 654,20 | zieht nach | 18.12. 15:46 |
| V | trend_tag (Lern) | 430,06 | 430,49 | zieht nach | 18.12. 16:39 |
| COST | ruecksetzer_tag (Lern) | 1.049 | 1.026 | 1.096 | 23.12. 16:23 |

## Trades
```
GESAMT: 12 Trades · Treffer 25% · Schnitt -0.67R · Summe -8.1R · PF 0.24 · -21.86 $
  normal: 1 Trades · Treffer 0% · Schnitt -1.32R · Summe -1.3R · PF 0.00 · -5.65 $
  Lern-Trades: 11 Trades · Treffer 27% · Schnitt -0.62R · Summe -6.8R · PF 0.28 · -16.21 $
  breakout_1h: 1 Trades · Treffer 0% · Schnitt -1.23R · Summe -1.2R · PF 0.00 · -1.64 $
  breakout_tag: 2 Trades · Treffer 50% · Schnitt -0.35R · Summe -0.7R · PF 0.58 · -1.60 $
  breakout_tag_lauf: 3 Trades · Treffer 33% · Schnitt -0.62R · Summe -1.9R · PF 0.20 · -5.88 $
  ruecksetzer_4h: 5 Trades · Treffer 0% · Schnitt -1.10R · Summe -5.5R · PF 0.00 · -14.18 $
  umkehr_4h: 1 Trades · Treffer 100% · Schnitt +1.16R · Summe +1.2R · PF inf · +1.44 $
Schatten-Trades (nicht genommen): 226 fertig, Summe -62.4R
```

## Letzte Trades – Urteil

| # | Wert | Strategie | R | Ausstieg | Urteil |
|---|---|---|---|---|---|
| 13 | BITI | breakout_tag_lauf (Lern) | +0.47 | Nachzieh-Stop | Können: Plan ging auf |
| 12 | SH | breakout_tag_lauf (Lern) | -1.00 | Stop | Pech: normaler Verlust nach Regeln |
| 11 | SETH | breakout_tag_lauf | -1.32 | Stop | Pech: normaler Verlust nach Regeln |
| 10 | TSLA | breakout_tag (Lern) | -1.65 | Stop | Fehler: gegen den Markt-Trend gekauft |
| 9 | PG | breakout_tag (Lern) | +0.95 | Zeit | Glück: Gewinn gegen den Markt-Trend |
| 8 | DOGE | ruecksetzer_4h (Lern) | -1.19 | Stop | Fehler: kein volles Signal |
| 7 | BTC | ruecksetzer_4h (Lern) | -1.25 | Stop | Fehler: kein volles Signal |
| 6 | LINK | ruecksetzer_4h (Lern) | -0.66 | Zeit | Fehler: kein volles Signal |

## Strategie-Noten (wer hat Vorrang?)

Erwartung = Backtest (zählt wie 30 Trades) + echte Signale live. Gewicht = Faktor in der Rangliste. Unter −0,10R → pausiert (nur Schatten).

| Strategie | Backtest R | Live-Trades | Live Summe R | Erwartung R | Gewicht | Status |
|---|---|---|---|---|---|---|
| breakout_ktag | +0.21 (37) | 0 | +0.0 | +0.212 | 1.85 | ✅ normal + Lern |
| umkehr_4h | +0.02 (96) | 0 | +0.0 | +0.022 | 1.09 | 🧪 nur Lern-Trades |
| trend_tag | +0.06 (398) | 1 | -1.5 | +0.007 | 1.03 | nur Schatten |
| ruecksetzer_tag | +0.03 (705) | 2 | -1.9 | -0.030 | 0.88 | 🧪 nur Lern-Trades |
| breakout_tag_lauf | +0.16 (471) | 10 | -6.2 | -0.033 | 0.87 | nur Schatten |
| breakout_tag | +0.02 (1219) | 9 | -4.4 | -0.095 | 0.62 | nur Schatten |
| umkehr_tag | -0.12 (181) | 0 | +0.0 | -0.124 | 0.50 | ⏸️ pausiert |
| ruecksetzer_4h | -0.13 (76) | 0 | +0.0 | -0.127 | 0.49 | ⏸️ pausiert |
| breakout_4h | -0.17 (384) | 0 | +0.0 | -0.170 | 0.32 | nur Schatten |
| trend_ktag | -0.21 (35) | 0 | +0.0 | -0.211 | 0.25 | ⏸️ pausiert |
| breakout_1h | -0.36 (1426) | 0 | +0.0 | -0.361 | 0.25 | nur Schatten |

## Beste Kandidaten gerade (Rangliste)

| Wert | Strategie | Signal | Punkte | Info |
|---|---|---|---|---|
| BITI | trend_tag | JA | 0.98 | Trend +327%/Jahr, Gleichmaessig R2 0.65, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| MA | trend_tag | JA | 0.92 | Trend +75%/Jahr, Gleichmaessig R2 0.74, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| V | trend_tag | JA | 0.90 | Trend +77%/Jahr, Gleichmaessig R2 0.79, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| PG | trend_tag | JA | 0.82 | Trend +101%/Jahr, Gleichmaessig R2 0.92, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| COST | trend_tag | JA | 0.75 | Trend +78%/Jahr, Gleichmaessig R2 0.69, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| V | breakout_tag_lauf | nein | 0.74 | Schluss 446.89 vs 55-Tage-Hoch 447.41, SMA200 363.26 |
| MA | breakout_tag_lauf | nein | 0.72 | Schluss 683.18 vs 55-Tage-Hoch 685.49, SMA200 562.32 |
| SETH | trend_tag | JA | 0.70 | Trend +435%/Jahr, Gleichmaessig R2 0.75, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| LLY | trend_tag | nein | 0.68 | Trend +94%/Jahr, Gleichmaessig R2 0.66, Tempo ja Gleichm. ja Ebenen nein Abstand ja |
| BITI | ruecksetzer_tag | nein | 0.68 | Trend ja Ruecklauf ja RSI nein Ausloeser ja |

_Ehrlich: Ein Urteil gibt es erst nach ca. 30 Trades. +50 % im Monat schaffen auch gute Bots praktisch nie – das Risiko wird dafür nicht erhöht._
