# Bericht – Trading-Bot v3.3

Stand: **17.12.2026 17:42** Wien · Paper-Konto · automatisch geschrieben

| | Wert |
|---|---|
| Konto | **481,09 $** (-3.8% seit Start 26.11.2026) |
| Ziel (+50 % in 1 Monat, sehr hoch) | 749,85 $ |
| Bitcoin halten | -25.0% |
| S&P 500 (SPY) halten | -0.2% |
| Markt-Filter | Bitcoin über 200-Tage-Schnitt: False · SPY: False |
| KI-Ampel | keine gültige |
| Bot | an |

## Offene Positionen

| Wert | Strategie | Einstieg | Stop | Ziel | seit |
|---|---|---|---|---|---|
| BITI | breakout_tag_lauf (Lern) | 54,39 | 56,69 | zieht nach | 09.12. 15:57 |

## Trades
```
GESAMT: 11 Trades · Treffer 18% · Schnitt -0.78R · Summe -8.6R · PF 0.20 · -24.08 $
  normal: 1 Trades · Treffer 0% · Schnitt -1.32R · Summe -1.3R · PF 0.00 · -5.65 $
  Lern-Trades: 10 Trades · Treffer 20% · Schnitt -0.72R · Summe -7.2R · PF 0.23 · -18.43 $
  breakout_1h: 1 Trades · Treffer 0% · Schnitt -1.23R · Summe -1.2R · PF 0.00 · -1.64 $
  breakout_tag: 2 Trades · Treffer 50% · Schnitt -0.35R · Summe -0.7R · PF 0.58 · -1.60 $
  breakout_tag_lauf: 2 Trades · Treffer 0% · Schnitt -1.16R · Summe -2.3R · PF 0.00 · -8.10 $
  ruecksetzer_4h: 5 Trades · Treffer 0% · Schnitt -1.10R · Summe -5.5R · PF 0.00 · -14.18 $
  umkehr_4h: 1 Trades · Treffer 100% · Schnitt +1.16R · Summe +1.2R · PF inf · +1.44 $
Schatten-Trades (nicht genommen): 128 fertig, Summe -57.2R
```

## Letzte Trades – Urteil

| # | Wert | Strategie | R | Ausstieg | Urteil |
|---|---|---|---|---|---|
| 12 | SH | breakout_tag_lauf (Lern) | -1.00 | Stop | Pech: normaler Verlust nach Regeln |
| 11 | SETH | breakout_tag_lauf | -1.32 | Stop | Pech: normaler Verlust nach Regeln |
| 10 | TSLA | breakout_tag (Lern) | -1.65 | Stop | Fehler: gegen den Markt-Trend gekauft |
| 9 | PG | breakout_tag (Lern) | +0.95 | Zeit | Glück: Gewinn gegen den Markt-Trend |
| 8 | DOGE | ruecksetzer_4h (Lern) | -1.19 | Stop | Fehler: kein volles Signal |
| 7 | BTC | ruecksetzer_4h (Lern) | -1.25 | Stop | Fehler: kein volles Signal |
| 6 | LINK | ruecksetzer_4h (Lern) | -0.66 | Zeit | Fehler: kein volles Signal |
| 5 | SOL | ruecksetzer_4h (Lern) | -1.25 | Stop | Fehler: kein volles Signal |

## Strategie-Noten (wer hat Vorrang?)

Erwartung = Backtest (zählt wie 30 Trades) + echte Signale live. Gewicht = Faktor in der Rangliste. Unter −0,10R → pausiert (nur Schatten).

| Strategie | Backtest R | Live-Trades | Live Summe R | Erwartung R | Gewicht | Status |
|---|---|---|---|---|---|---|
| breakout_ktag | +0.21 (37) | 0 | +0.0 | +0.212 | 1.85 | ✅ normal + Lern |
| umkehr_4h | +0.02 (96) | 0 | +0.0 | +0.022 | 1.09 | 🧪 nur Lern-Trades |
| trend_tag | +0.06 (398) | 1 | -1.5 | +0.007 | 1.03 | 🧪 nur Lern-Trades |
| ruecksetzer_tag | +0.03 (705) | 1 | -0.9 | +0.003 | 1.01 | 🧪 nur Lern-Trades |
| breakout_tag_lauf | +0.16 (471) | 5 | -6.4 | -0.045 | 0.82 | 🧪 nur Lern-Trades |
| breakout_tag | +0.02 (1219) | 6 | -2.8 | -0.056 | 0.77 | 🧪 nur Lern-Trades |
| umkehr_tag | -0.12 (181) | 0 | +0.0 | -0.124 | 0.50 | ⏸️ pausiert |
| ruecksetzer_4h | -0.13 (76) | 0 | +0.0 | -0.127 | 0.49 | ⏸️ pausiert |
| breakout_4h | -0.17 (384) | 0 | +0.0 | -0.170 | 0.32 | ⏸️ pausiert |
| trend_ktag | -0.21 (35) | 0 | +0.0 | -0.211 | 0.25 | ⏸️ pausiert |
| breakout_1h | -0.36 (1426) | 0 | +0.0 | -0.361 | 0.25 | nur Schatten |

## Beste Kandidaten gerade (Rangliste)

| Wert | Strategie | Signal | Punkte | Info |
|---|---|---|---|---|
| MA | trend_tag | JA | 0.91 | Trend +72%/Jahr, Gleichmaessig R2 0.73, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| V | trend_tag | JA | 0.91 | Trend +75%/Jahr, Gleichmaessig R2 0.79, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| PG | trend_tag | JA | 0.91 | Trend +98%/Jahr, Gleichmaessig R2 0.91, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| BITI | breakout_tag_lauf | JA | 0.86 | Schluss 62.64 vs 55-Tage-Hoch 60.50, SMA200 46.06 |
| BITI | breakout_tag | JA | 0.80 | Schluss 62.64 vs 55-Tage-Hoch 60.50, SMA200 46.06 |
| MA | ruecksetzer_tag | nein | 0.74 | Trend ja Ruecklauf ja RSI ja Ausloeser nein |
| LLY | trend_tag | nein | 0.74 | Trend +92%/Jahr, Gleichmaessig R2 0.64, Tempo ja Gleichm. ja Ebenen nein Abstand ja |
| LLY | ruecksetzer_tag | nein | 0.72 | Trend ja Ruecklauf ja RSI ja Ausloeser nein |
| KO | trend_tag | nein | 0.66 | Trend +38%/Jahr, Gleichmaessig R2 0.61, Tempo ja Gleichm. ja Ebenen nein Abstand ja |
| AAPL | trend_tag | nein | 0.65 | Trend +42%/Jahr, Gleichmaessig R2 0.67, Tempo ja Gleichm. ja Ebenen nein Abstand ja |

_Ehrlich: Ein Urteil gibt es erst nach ca. 30 Trades. +50 % im Monat schaffen auch gute Bots praktisch nie – das Risiko wird dafür nicht erhöht._
