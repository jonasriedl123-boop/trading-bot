# Bericht – Trading-Bot v3.3

Stand: **12.12.2026 00:09** Wien · Paper-Konto · automatisch geschrieben

| | Wert |
|---|---|
| Konto | **487,95 $** (-2.4% seit Start 26.11.2026) |
| Ziel (+50 % in 1 Monat, sehr hoch) | 749,85 $ |
| Bitcoin halten | -23.2% |
| S&P 500 (SPY) halten | -1.5% |
| Markt-Filter | Bitcoin über 200-Tage-Schnitt: False · SPY: False |
| KI-Ampel | keine gültige |
| Bot | an |

## Offene Positionen

| Wert | Strategie | Einstieg | Stop | Ziel | seit |
|---|---|---|---|---|---|
| BITI | breakout_tag_lauf (Lern) | 54,39 | 50,38 | zieht nach | 09.12. 15:57 |

## Trades
```
GESAMT: 9 Trades · Treffer 22% · Schnitt -0.69R · Summe -6.2R · PF 0.25 · -15.98 $
  normal: 0 Trades
  Lern-Trades: 9 Trades · Treffer 22% · Schnitt -0.69R · Summe -6.2R · PF 0.25 · -15.98 $
  breakout_1h: 1 Trades · Treffer 0% · Schnitt -1.23R · Summe -1.2R · PF 0.00 · -1.64 $
  breakout_tag: 2 Trades · Treffer 50% · Schnitt -0.35R · Summe -0.7R · PF 0.58 · -1.60 $
  ruecksetzer_4h: 5 Trades · Treffer 0% · Schnitt -1.10R · Summe -5.5R · PF 0.00 · -14.18 $
  umkehr_4h: 1 Trades · Treffer 100% · Schnitt +1.16R · Summe +1.2R · PF inf · +1.44 $
Schatten-Trades (nicht genommen): 99 fertig, Summe -50.2R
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
| umkehr_4h | +0.02 (96) | 0 | +0.0 | +0.022 | 1.09 | 🧪 nur Lern-Trades |
| breakout_tag_lauf | +0.16 (471) | 3 | -4.4 | +0.015 | 1.06 | 🧪 nur Lern-Trades |
| trend_tag | +0.06 (398) | 1 | -1.5 | +0.007 | 1.03 | 🧪 nur Lern-Trades |
| ruecksetzer_tag | +0.03 (705) | 1 | -0.9 | +0.003 | 1.01 | 🧪 nur Lern-Trades |
| breakout_tag | +0.02 (1219) | 5 | -3.4 | -0.076 | 0.70 | 🧪 nur Lern-Trades |
| umkehr_tag | -0.12 (181) | 0 | +0.0 | -0.124 | 0.50 | ⏸️ pausiert |
| ruecksetzer_4h | -0.13 (76) | 0 | +0.0 | -0.127 | 0.49 | ⏸️ pausiert |
| breakout_4h | -0.17 (384) | 0 | +0.0 | -0.170 | 0.32 | ⏸️ pausiert |
| trend_ktag | -0.21 (35) | 0 | +0.0 | -0.211 | 0.25 | ⏸️ pausiert |
| breakout_1h | -0.36 (1426) | 0 | +0.0 | -0.361 | 0.25 | nur Schatten |

## Beste Kandidaten gerade (Rangliste)

| Wert | Strategie | Signal | Punkte | Info |
|---|---|---|---|---|
| BITI | breakout_tag_lauf | nein | 1.04 | Schluss 58.02 vs 55-Tage-Hoch 58.16, SMA200 45.96 |
| LLY | trend_tag | JA | 0.92 | Trend +90%/Jahr, Gleichmaessig R2 0.63, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| PG | trend_tag | JA | 0.91 | Trend +93%/Jahr, Gleichmaessig R2 0.88, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| V | trend_tag | JA | 0.90 | Trend +75%/Jahr, Gleichmaessig R2 0.78, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| MA | trend_tag | JA | 0.90 | Trend +72%/Jahr, Gleichmaessig R2 0.73, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| KO | trend_tag | JA | 0.84 | Trend +41%/Jahr, Gleichmaessig R2 0.66, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| COST | trend_tag | JA | 0.81 | Trend +75%/Jahr, Gleichmaessig R2 0.67, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| WMT | trend_tag | JA | 0.75 | Trend +84%/Jahr, Gleichmaessig R2 0.65, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| SETH | breakout_tag_lauf | nein | 0.74 | Schluss 52.68 vs 55-Tage-Hoch 53.81, SMA200 43.48 |
| BITI | breakout_tag | nein | 0.69 | Schluss 58.02 vs 55-Tage-Hoch 58.16, SMA200 45.96 |

_Ehrlich: Ein Urteil gibt es erst nach ca. 30 Trades. +50 % im Monat schaffen auch gute Bots praktisch nie – das Risiko wird dafür nicht erhöht._
