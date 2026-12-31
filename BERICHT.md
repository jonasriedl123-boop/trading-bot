# Bericht – Trading-Bot v5.1

Stand: **31.12.2026 19:06** Wien · Paper-Konto · automatisch geschrieben

| | Wert |
|---|---|
| Konto | **480,03 $** (-4.0% seit Start 26.11.2026) |
| Ziel (+50 % in 1 Monat, sehr hoch) | 749,85 $ |
| Echtgeld-Regel | 0/30 Trades seit v4, Summe +0.00 $ → noch nicht |
| Bitcoin halten | -19.4% |
| S&P 500 (SPY) halten | +0.5% |
| Markt-Filter | Bitcoin über 200-Tage-Schnitt: False · SPY: False · SPY höher als vor 20 Tagen: False |
| KI-Ampel | keine gültige |
| Bot | an |

## Offene Positionen

| Wert | Strategie | Einstieg | Stop | Ziel | seit |
|---|---|---|---|---|---|
| EW | rsi2_tag | 104,18 | 98,36 | Erholung (max. 10 Tage) | 31.12. 15:36 |
| VTRS | rsi2_tag | 19,04 | 17,50 | Erholung (max. 10 Tage) | 31.12. 15:36 |
| META | rsi2_tag | 701,21 | 635,60 | Erholung (max. 10 Tage) | 31.12. 15:36 |

## Kern-Depot (v5, Signal vom Monatsende 2026-11)

| ETF | Regel sagt | Wert jetzt | Plus/Minus |
|---|---|---|---|
| SPY | halten | 81.21 $ | -0.65 $ |
| EFA | Bargeld | – | – |
| IEF | Bargeld | – | – |
| GLD | Bargeld | – | – |
| VNQ | halten | 81.43 $ | -0.43 $ |

## Trades
```
SEIT v4: 0 Trades
GESAMT: 15 Trades · Treffer 40% · Schnitt -0.44R · Summe -6.6R · PF 0.38 · -18.24 $
  normal: 1 Trades · Treffer 0% · Schnitt -1.32R · Summe -1.3R · PF 0.00 · -5.65 $
  Lern-Trades: 14 Trades · Treffer 43% · Schnitt -0.38R · Summe -5.3R · PF 0.44 · -12.59 $
  breakout_1h: 1 Trades · Treffer 0% · Schnitt -1.23R · Summe -1.2R · PF 0.00 · -1.64 $
  breakout_tag: 2 Trades · Treffer 50% · Schnitt -0.35R · Summe -0.7R · PF 0.58 · -1.60 $
  breakout_tag_lauf: 3 Trades · Treffer 33% · Schnitt -0.62R · Summe -1.9R · PF 0.20 · -5.88 $
  ruecksetzer_4h: 5 Trades · Treffer 0% · Schnitt -1.10R · Summe -5.5R · PF 0.00 · -14.18 $
  ruecksetzer_tag: 1 Trades · Treffer 100% · Schnitt +0.18R · Summe +0.2R · PF inf · +0.42 $
  trend_tag: 2 Trades · Treffer 100% · Schnitt +0.67R · Summe +1.3R · PF inf · +3.20 $
  umkehr_4h: 1 Trades · Treffer 100% · Schnitt +1.16R · Summe +1.2R · PF inf · +1.44 $
Schatten-Trades (nicht genommen): 228 fertig, Summe -62.8R
```

## Letzte Trades – Urteil

| # | Wert | Strategie | R | Ausstieg | Urteil |
|---|---|---|---|---|---|
| 16 | COST | ruecksetzer_tag (Lern) | +0.18 | Experiment beendet (v4) | Glück: Gewinn gegen den Markt-Trend |
| 15 | V | trend_tag (Lern) | +0.60 | Experiment beendet (v4) | Glück: Gewinn gegen den Markt-Trend |
| 14 | MA | trend_tag (Lern) | +0.74 | Experiment beendet (v4) | Glück: Gewinn gegen den Markt-Trend |
| 13 | BITI | breakout_tag_lauf (Lern) | +0.47 | Nachzieh-Stop | Können: Plan ging auf |
| 12 | SH | breakout_tag_lauf (Lern) | -1.00 | Stop | Pech: normaler Verlust nach Regeln |
| 11 | SETH | breakout_tag_lauf | -1.32 | Stop | Pech: normaler Verlust nach Regeln |
| 10 | TSLA | breakout_tag (Lern) | -1.65 | Stop | Fehler: gegen den Markt-Trend gekauft |
| 9 | PG | breakout_tag (Lern) | +0.95 | Zeit | Glück: Gewinn gegen den Markt-Trend |

## Strategie-Noten (wer hat Vorrang?)

Erwartung = Backtest (zählt wie 30 Trades) + echte Signale live. Gewicht = Faktor in der Rangliste. Unter −0,10R → pausiert (nur Schatten).

| Strategie | Backtest R | Live-Trades | Live Summe R | Erwartung R | Gewicht | Status |
|---|---|---|---|---|---|---|
| breakout_ktag | +0.21 (37) | 0 | +0.0 | +0.212 | 1.85 | nur Schatten |
| rsi2_tag | +0.03 (11488) | 0 | +0.0 | +0.031 | 1.12 | ✅ normal + Lern |
| trend_tag | +0.07 (423) | 1 | -1.5 | +0.020 | 1.08 | nur Schatten |
| umkehr_4h | +0.00 (80) | 0 | +0.0 | +0.002 | 1.01 | nur Schatten |
| breakout_tag_lauf | +0.20 (487) | 10 | -6.2 | -0.003 | 0.99 | nur Schatten |
| ruecksetzer_tag | +0.03 (719) | 2 | -1.9 | -0.033 | 0.87 | nur Schatten |
| breakout_tag | +0.04 (1268) | 9 | -4.4 | -0.080 | 0.68 | nur Schatten |
| ruecksetzer_4h | -0.10 (74) | 0 | +0.0 | -0.104 | 0.58 | nur Schatten |
| umkehr_tag | -0.13 (176) | 0 | +0.0 | -0.126 | 0.50 | nur Schatten |
| breakout_4h | -0.16 (372) | 0 | +0.0 | -0.156 | 0.38 | nur Schatten |
| trend_ktag | -0.21 (35) | 0 | +0.0 | -0.211 | 0.25 | nur Schatten |
| breakout_1h | -0.35 (1377) | 0 | +0.0 | -0.355 | 0.25 | nur Schatten |

## Beste Kandidaten gerade (Rangliste)

| Wert | Strategie | Signal | Punkte | Info |
|---|---|---|---|---|
| BITI | trend_tag | JA | 1.03 | Trend +412%/Jahr, Gleichmaessig R2 0.69, Tempo ja Gleichm. ja Ebenen ja Abstand ja |
| AAPL | rsi2_tag | JA | 1.00 | RSI2 12.9 (unter 15: ja), +9% ueber SMA200 (ja) |
| ABNB | rsi2_tag | JA | 1.00 | RSI2 11.9 (unter 15: ja), +15% ueber SMA200 (ja) |
| AEE | rsi2_tag | JA | 1.00 | RSI2 13.5 (unter 15: ja), +0% ueber SMA200 (ja) |
| AME | rsi2_tag | JA | 1.00 | RSI2 14.4 (unter 15: ja), +1% ueber SMA200 (ja) |
| AMT | rsi2_tag | JA | 1.00 | RSI2 9.5 (unter 15: ja), +12% ueber SMA200 (ja) |
| AOS | rsi2_tag | JA | 1.00 | RSI2 11.2 (unter 15: ja), +0% ueber SMA200 (ja) |
| ARES | rsi2_tag | JA | 1.00 | RSI2 7.3 (unter 15: ja), +4% ueber SMA200 (ja) |
| BAX | rsi2_tag | JA | 1.00 | RSI2 8.4 (unter 15: ja), +14% ueber SMA200 (ja) |
| BF.B | rsi2_tag | JA | 1.00 | RSI2 10.1 (unter 15: ja), +0% ueber SMA200 (ja) |

_Ehrlich: Ein Urteil gibt es erst nach ca. 30 Trades. +50 % im Monat schaffen auch gute Bots praktisch nie – das Risiko wird dafür nicht erhöht._
