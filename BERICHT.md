# Bericht – Trading-Bot v3.2

Stand: **08.12.2026 15:21** Wien · Paper-Konto · automatisch geschrieben

| | Wert |
|---|---|
| Konto | **483,72 $** (-3.2% seit Start 26.11.2026) |
| Ziel (+50 % in 1 Monat, sehr hoch) | 749,85 $ |
| Bitcoin halten | -21.9% |
| S&P 500 (SPY) halten | +1.0% |
| Markt-Filter | Bitcoin über 200-Tage-Schnitt: False · SPY: False |
| KI-Ampel | keine gültige |
| Bot | an |

## Offene Positionen

keine

## Trades
```
GESAMT: 9 Trades · Treffer 22% · Schnitt -0.69R · Summe -6.2R · PF 0.25 · -15.98 $
  normal: 0 Trades
  Lern-Trades: 9 Trades · Treffer 22% · Schnitt -0.69R · Summe -6.2R · PF 0.25 · -15.98 $
  breakout_1h: 1 Trades · Treffer 0% · Schnitt -1.23R · Summe -1.2R · PF 0.00 · -1.64 $
  breakout_tag: 2 Trades · Treffer 50% · Schnitt -0.35R · Summe -0.7R · PF 0.58 · -1.60 $
  ruecksetzer_4h: 5 Trades · Treffer 0% · Schnitt -1.10R · Summe -5.5R · PF 0.00 · -14.18 $
  umkehr_4h: 1 Trades · Treffer 100% · Schnitt +1.16R · Summe +1.2R · PF inf · +1.44 $
Schatten-Trades (nicht genommen): 89 fertig, Summe -43.7R
```

## Letzte Trades – Urteil

| # | Wert | Strategie | R | Ausstieg | Urteil |
|---|---|---|---|---|---|
| 10 | TSLA | breakout_tag (Lern) | -1.65 | Stop | Fehler: gegen den Markt-Trend gekauft |
| 9 | PG | breakout_tag (Lern) | +0.95 | Zeit | Glück: Gewinn gegen den Markt-Trend |
| 8 | DOGE | ruecksetzer_4h (Lern) | -1.19 | Stop | Fehler: kein volles Signal |
| 7 | BTC | ruecksetzer_4h (Lern) | -1.25 | Stop | Fehler: kein volles Signal |
| 6 | LINK | ruecksetzer_4h (Lern) | -0.66 | Zeit | Fehler: kein volles Signal |
| 5 | SOL | ruecksetzer_4h (Lern) | -1.25 | Stop | Fehler: kein volles Signal |
| 4 | SOL | ruecksetzer_4h (Lern) | -1.13 | Stop | Fehler: kein volles Signal |
| 3 | XRP | umkehr_4h (Lern) | +1.16 | Ziel | Glück: Gewinn ohne volles Signal |

## Strategie-Noten (wer hat Vorrang?)

Erwartung = Backtest (zählt wie 30 Trades) + echte Signale live. Gewicht = Faktor in der Rangliste. Unter −0,10R → pausiert (nur Schatten).

| Strategie | Backtest R | Live-Trades | Live Summe R | Erwartung R | Gewicht | Status |
|---|---|---|---|---|---|---|
| breakout_ktag | +0.21 (37) | 0 | +0.0 | +0.212 | 1.85 | ✅ normal + Lern |
| ruecksetzer_tag | +0.03 (705) | 0 | +0.0 | +0.032 | 1.13 | 🧪 nur Lern-Trades |
| umkehr_4h | +0.02 (96) | 0 | +0.0 | +0.022 | 1.09 | 🧪 nur Lern-Trades |
| breakout_tag_lauf | +0.16 (471) | 3 | -4.4 | +0.015 | 1.06 | 🧪 nur Lern-Trades |
| trend_tag | +0.06 (398) | 1 | -1.5 | +0.007 | 1.03 | 🧪 nur Lern-Trades |
| breakout_tag | +0.02 (1219) | 4 | -3.8 | -0.092 | 0.63 | 🧪 nur Lern-Trades |
| umkehr_tag | -0.12 (181) | 0 | +0.0 | -0.124 | 0.50 | ⏸️ pausiert |
| ruecksetzer_4h | -0.13 (76) | 0 | +0.0 | -0.127 | 0.49 | ⏸️ pausiert |
| breakout_4h | -0.17 (384) | 0 | +0.0 | -0.170 | 0.32 | ⏸️ pausiert |
| trend_ktag | -0.21 (35) | 0 | +0.0 | -0.211 | 0.25 | ⏸️ pausiert |
| breakout_1h | -0.36 (1426) | 0 | +0.0 | -0.361 | 0.25 | nur Schatten |

## Beste Kandidaten gerade (Rangliste)

| Wert | Strategie | Signal | Punkte | Info |
|---|---|---|---|---|
| BITI | breakout_tag_lauf | JA | 1.15 | Schluss 57.84 vs 55-Tage-Hoch 56.68, SMA200 45.97 |
| MA | breakout_tag_lauf | JA | 0.95 | Schluss 674.55 vs 55-Tage-Hoch 672.68, SMA200 550.88 |
| LLY | trend_tag | JA | 0.92 | Trend +89%/Jahr, Gleichmaessig R2 0.63, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| MA | trend_tag | JA | 0.92 | Trend +67%/Jahr, Gleichmaessig R2 0.70, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| PG | breakout_tag_lauf | JA | 0.89 | Schluss 176.77 vs 55-Tage-Hoch 175.88, SMA200 150.97 |
| V | trend_tag | JA | 0.89 | Trend +70%/Jahr, Gleichmaessig R2 0.76, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| KO | trend_tag | JA | 0.86 | Trend +41%/Jahr, Gleichmaessig R2 0.66, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| LLY | breakout_tag_lauf | nein | 0.84 | Schluss 1428.54 vs 55-Tage-Hoch 1443.50, SMA200 1136.26 |
| AAPL | trend_tag | JA | 0.83 | Trend +55%/Jahr, Gleichmaessig R2 0.86, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| COST | trend_tag | JA | 0.81 | Trend +70%/Jahr, Gleichmaessig R2 0.63, Tempo ja Gleichm. ja Ebenen ja Abstand ja |

_Ehrlich: Ein Urteil gibt es erst nach ca. 30 Trades. +50 % im Monat schaffen auch gute Bots praktisch nie – das Risiko wird dafür nicht erhöht._
