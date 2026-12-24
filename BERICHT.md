# Bericht – Trading-Bot v3.6

Stand: **24.12.2026 06:50** Wien · Paper-Konto · automatisch geschrieben

| | Wert |
|---|---|
| Konto | **481,37 $** (-3.7% seit Start 26.11.2026) |
| Ziel (+50 % in 1 Monat, sehr hoch) | 749,85 $ |
| Bitcoin halten | -22.0% |
| S&P 500 (SPY) halten | +2.5% |
| Markt-Filter | Bitcoin über 200-Tage-Schnitt: False · SPY: False |
| KI-Ampel | keine gültige |
| Bot | an |

## Offene Positionen

| Wert | Strategie | Einstieg | Stop | Ziel | seit |
|---|---|---|---|---|---|
| MA | trend_tag (Lern) | 653,55 | 632,83 | zieht nach | 18.12. 15:46 |
| V | trend_tag (Lern) | 430,06 | 415,07 | zieht nach | 18.12. 16:39 |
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
Schatten-Trades (nicht genommen): 185 fertig, Summe -58.6R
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
| ruecksetzer_tag | +0.03 (705) | 1 | -0.9 | +0.003 | 1.01 | 🧪 nur Lern-Trades |
| breakout_tag | +0.02 (1219) | 9 | -4.4 | -0.095 | 0.62 | nur Schatten |
| breakout_tag_lauf | +0.16 (471) | 9 | -9.0 | -0.106 | 0.58 | nur Schatten |
| umkehr_tag | -0.12 (181) | 0 | +0.0 | -0.124 | 0.50 | ⏸️ pausiert |
| ruecksetzer_4h | -0.13 (76) | 0 | +0.0 | -0.127 | 0.49 | ⏸️ pausiert |
| breakout_4h | -0.17 (384) | 0 | +0.0 | -0.170 | 0.32 | nur Schatten |
| trend_ktag | -0.21 (35) | 0 | +0.0 | -0.211 | 0.25 | ⏸️ pausiert |
| breakout_1h | -0.36 (1426) | 0 | +0.0 | -0.361 | 0.25 | nur Schatten |

## Beste Kandidaten gerade (Rangliste)

| Wert | Strategie | Signal | Punkte | Info |
|---|---|---|---|---|
| V | trend_tag | JA | 0.88 | Trend +75%/Jahr, Gleichmaessig R2 0.79, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| MA | trend_tag | JA | 0.87 | Trend +72%/Jahr, Gleichmaessig R2 0.73, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| PG | trend_tag | JA | 0.83 | Trend +101%/Jahr, Gleichmaessig R2 0.92, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| V | ruecksetzer_tag | nein | 0.72 | Trend ja Ruecklauf ja RSI nein Ausloeser ja |
| MA | ruecksetzer_tag | nein | 0.71 | Trend ja Ruecklauf ja RSI nein Ausloeser ja |
| LLY | trend_tag | nein | 0.68 | Trend +90%/Jahr, Gleichmaessig R2 0.63, Tempo ja Gleichm. ja Ebenen nein Abstand ja |
| PG | ruecksetzer_tag | nein | 0.67 | Trend ja Ruecklauf ja RSI nein Ausloeser ja |
| LLY | ruecksetzer_tag | nein | 0.67 | Trend ja Ruecklauf ja RSI ja Ausloeser nein |
| BITI | trend_tag | nein | 0.65 | Trend +254%/Jahr, Gleichmaessig R2 0.52, Tempo ja Gleichm. nein Ebenen nein Abstand ja |
| BITI | ruecksetzer_tag | nein | 0.63 | Trend ja Ruecklauf ja RSI nein Ausloeser nein |

_Ehrlich: Ein Urteil gibt es erst nach ca. 30 Trades. +50 % im Monat schaffen auch gute Bots praktisch nie – das Risiko wird dafür nicht erhöht._
