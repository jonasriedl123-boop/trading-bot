# Bericht – Trading-Bot v3.2

Stand: **02.12.2026 16:47** Wien · Paper-Konto · automatisch geschrieben

| | Wert |
|---|---|
| Konto | **488,67 $** (-2.2% seit Start 26.11.2026) |
| Ziel (+50 % in 1 Monat, sehr hoch) | 749,85 $ |
| Bitcoin halten | -2.4% |
| S&P 500 (SPY) halten | +3.0% |
| Markt-Filter | Bitcoin über 200-Tage-Schnitt: False · SPY: True |
| KI-Ampel | keine gültige |
| Bot | an |

## Offene Positionen

| Wert | Strategie | Einstieg | Stop | Ziel | seit |
|---|---|---|---|---|---|
| PG | breakout_tag (Lern) | 172,63 | 167,82 | 182,07 | 27.11. 15:55 |
| DOGE/USD | ruecksetzer_4h (Lern) | 0,0591 | 0,0572 | 0,0631 | 01.12. 11:13 |
| TSLA | breakout_tag (Lern) | 418,90 | 389,92 | 477,63 | 01.12. 16:13 |

## Trades
```
GESAMT: 6 Trades · Treffer 17% · Schnitt -0.73R · Summe -4.4R · PF 0.21 · -11.53 $
  normal: 0 Trades
  Lern-Trades: 6 Trades · Treffer 17% · Schnitt -0.73R · Summe -4.4R · PF 0.21 · -11.53 $
  breakout_1h: 1 Trades · Treffer 0% · Schnitt -1.23R · Summe -1.2R · PF 0.00 · -1.64 $
  ruecksetzer_4h: 4 Trades · Treffer 0% · Schnitt -1.07R · Summe -4.3R · PF 0.00 · -11.33 $
  umkehr_4h: 1 Trades · Treffer 100% · Schnitt +1.16R · Summe +1.2R · PF inf · +1.44 $
Schatten-Trades (nicht genommen): 35 fertig, Summe -21.5R
```

## Letzte Trades – Urteil

| # | Wert | Strategie | R | Ausstieg | Urteil |
|---|---|---|---|---|---|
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
| TSLA | breakout_tag_lauf | JA | 1.34 | Schluss 424.46 vs 55-Tage-Hoch 413.73, SMA200 381.02 |
| PG | breakout_tag_lauf | nein | 1.17 | Schluss 172.02 vs 55-Tage-Hoch 173.23, SMA200 150.64 |
| V | trend_tag | JA | 1.09 | Trend +64%/Jahr, Gleichmaessig R2 0.72, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| MA | trend_tag | JA | 1.08 | Trend +61%/Jahr, Gleichmaessig R2 0.66, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| MA | breakout_tag_lauf | nein | 1.05 | Schluss 661.42 vs 55-Tage-Hoch 672.68, SMA200 547.95 |
| PG | trend_tag | JA | 1.02 | Trend +74%/Jahr, Gleichmaessig R2 0.79, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| AAPL | trend_tag | JA | 1.02 | Trend +48%/Jahr, Gleichmaessig R2 0.73, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| KO | trend_tag | JA | 1.01 | Trend +40%/Jahr, Gleichmaessig R2 0.64, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| LLY | trend_tag | nein | 0.96 | Trend +77%/Jahr, Gleichmaessig R2 0.55, Tempo ja Gleichm. nein Ebenen ja Abstand ja |
| AAPL | breakout_tag_lauf | nein | 0.91 | Schluss 351.19 vs 55-Tage-Hoch 358.54, SMA200 305.76 |

_Ehrlich: Ein Urteil gibt es erst nach ca. 30 Trades. +50 % im Monat schaffen auch gute Bots praktisch nie – das Risiko wird dafür nicht erhöht._
