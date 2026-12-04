# Bericht – Trading-Bot v3.2

Stand: **04.12.2026 10:10** Wien · Paper-Konto · automatisch geschrieben

| | Wert |
|---|---|
| Konto | **486,88 $** (-2.6% seit Start 26.11.2026) |
| Ziel (+50 % in 1 Monat, sehr hoch) | 749,85 $ |
| Bitcoin halten | -16.3% |
| S&P 500 (SPY) halten | +3.1% |
| Markt-Filter | Bitcoin über 200-Tage-Schnitt: False · SPY: True |
| KI-Ampel | keine gültige |
| Bot | an |

## Offene Positionen

| Wert | Strategie | Einstieg | Stop | Ziel | seit |
|---|---|---|---|---|---|
| PG | breakout_tag (Lern) | 172,63 | 167,82 | 182,07 | 27.11. 15:55 |
| TSLA | breakout_tag (Lern) | 418,90 | 389,92 | 477,63 | 01.12. 16:13 |

## Trades
```
GESAMT: 7 Trades · Treffer 14% · Schnitt -0.79R · Summe -5.5R · PF 0.17 · -14.38 $
  normal: 0 Trades
  Lern-Trades: 7 Trades · Treffer 14% · Schnitt -0.79R · Summe -5.5R · PF 0.17 · -14.38 $
  breakout_1h: 1 Trades · Treffer 0% · Schnitt -1.23R · Summe -1.2R · PF 0.00 · -1.64 $
  ruecksetzer_4h: 5 Trades · Treffer 0% · Schnitt -1.10R · Summe -5.5R · PF 0.00 · -14.18 $
  umkehr_4h: 1 Trades · Treffer 100% · Schnitt +1.16R · Summe +1.2R · PF inf · +1.44 $
Schatten-Trades (nicht genommen): 46 fertig, Summe -24.9R
```

## Letzte Trades – Urteil

| # | Wert | Strategie | R | Ausstieg | Urteil |
|---|---|---|---|---|---|
| 8 | DOGE | ruecksetzer_4h (Lern) | -1.19 | Stop | Fehler: kein volles Signal |
| 7 | BTC | ruecksetzer_4h (Lern) | -1.25 | Stop | Fehler: kein volles Signal |
| 6 | LINK | ruecksetzer_4h (Lern) | -0.66 | Zeit | Fehler: kein volles Signal |
| 5 | SOL | ruecksetzer_4h (Lern) | -1.25 | Stop | Fehler: kein volles Signal |
| 4 | SOL | ruecksetzer_4h (Lern) | -1.13 | Stop | Fehler: kein volles Signal |
| 3 | XRP | umkehr_4h (Lern) | +1.16 | Ziel | Glück: Gewinn ohne volles Signal |
| 2 | LINK | breakout_1h (Lern) | -1.23 | Stop | Fehler: kein volles Signal |
| 1 | BTC | START | -0.42 | Start-Test fertig | Test (nur Technik) |

## Strategie-Noten (wer hat Vorrang?)

Erwartung = Backtest (zählt wie 30 Trades) + echte Signale live. Gewicht = Faktor in der Rangliste. Unter −0,10R → pausiert (nur Schatten).

| Strategie | Backtest R | Live-Trades | Live Summe R | Erwartung R | Gewicht | Status |
|---|---|---|---|---|---|---|
| breakout_ktag | +0.21 (37) | 0 | +0.0 | +0.212 | 1.85 | ✅ normal + Lern |
| breakout_tag_lauf | +0.16 (471) | 0 | +0.0 | +0.162 | 1.65 | 🧪 nur Lern-Trades |
| trend_tag | +0.06 (398) | 0 | +0.0 | +0.058 | 1.23 | 🧪 nur Lern-Trades |
| ruecksetzer_tag | +0.03 (705) | 0 | +0.0 | +0.032 | 1.13 | 🧪 nur Lern-Trades |
| breakout_tag | +0.02 (1219) | 0 | +0.0 | +0.024 | 1.10 | 🧪 nur Lern-Trades |
| umkehr_4h | +0.02 (96) | 0 | +0.0 | +0.022 | 1.09 | 🧪 nur Lern-Trades |
| umkehr_tag | -0.12 (181) | 0 | +0.0 | -0.124 | 0.50 | ⏸️ pausiert |
| ruecksetzer_4h | -0.13 (76) | 0 | +0.0 | -0.127 | 0.49 | ⏸️ pausiert |
| breakout_4h | -0.17 (384) | 0 | +0.0 | -0.170 | 0.32 | ⏸️ pausiert |
| trend_ktag | -0.21 (35) | 0 | +0.0 | -0.211 | 0.25 | ⏸️ pausiert |
| breakout_1h | -0.36 (1426) | 0 | +0.0 | -0.361 | 0.25 | nur Schatten |

## Beste Kandidaten gerade (Rangliste)

| Wert | Strategie | Signal | Punkte | Info |
|---|---|---|---|---|
| BITI | breakout_tag_lauf | JA | 1.57 | Schluss 52.88 vs 55-Tage-Hoch 49.68, SMA200 45.96 |
| PG | breakout_tag_lauf | JA | 1.44 | Schluss 175.15 vs 55-Tage-Hoch 174.32, SMA200 150.81 |
| TSLA | breakout_tag_lauf | JA | 1.30 | Schluss 424.76 vs 55-Tage-Hoch 424.59, SMA200 381.16 |
| MA | breakout_tag_lauf | nein | 1.25 | Schluss 666.83 vs 55-Tage-Hoch 672.68, SMA200 549.40 |
| V | breakout_tag_lauf | nein | 1.10 | Schluss 430.33 vs 55-Tage-Hoch 436.57, SMA200 353.18 |
| MA | trend_tag | JA | 1.08 | Trend +63%/Jahr, Gleichmaessig R2 0.67, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| V | trend_tag | JA | 1.08 | Trend +67%/Jahr, Gleichmaessig R2 0.74, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| PG | trend_tag | JA | 1.08 | Trend +81%/Jahr, Gleichmaessig R2 0.83, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| BITI | breakout_tag | JA | 1.05 | Schluss 52.88 vs 55-Tage-Hoch 49.68, SMA200 45.96 |
| AAPL | trend_tag | JA | 0.99 | Trend +52%/Jahr, Gleichmaessig R2 0.80, Tempo ja Gleichm. ja Ebenen ja Abstand ja |

_Ehrlich: Ein Urteil gibt es erst nach ca. 30 Trades. +50 % im Monat schaffen auch gute Bots praktisch nie – das Risiko wird dafür nicht erhöht._
