# Trade-Analysen (schreibt Claude jeden Sonntag)

Pro fertigem Trade (Nummer wie in `daten/trades.csv`): Was ist passiert? Welche News haben den Kurs bewegt?
Wie war die KI-Ampel? Urteil: **Können / Pech / Glück / Fehler**. Was lernt der Bot daraus?

Dazu am Ende jeder Woche: Schatten-Trades (von der KI gesperrt). Hatte die KI recht?

<!-- NEU -->

## Große Analyse 01.12.2026 – alles seit dem Start von v3 (26.11.)

### Stand
| | |
|---|---|
| Konto | **487,92 $** (−2,4 % seit 26.11.) |
| Bitcoin nur halten | −0,2 % |
| S&P 500 (SPY) nur halten | +2,7 % |
| Markt-Filter | Bitcoin **und** SPY unter dem 200-Tage-Schnitt → beide Märkte im Abwärtstrend |
| Trades fertig | 7 (1 Start-Test + 6 Lern-Trades), 1 Treffer |
| Gebühren | 2,53 $ von 11,72 $ Verlust (22 %) |

### Jeder fertige Trade
| # | Wert | Strategie | Volles Signal? | Markt-Filter | Max. Plus / Minus | Ausstieg | Ergebnis | Urteil |
|---|---|---|---|---|---|---|---|---|
| 1 | BTC | START | – | – | +0,04R / −0,25R | Test fertig | −0,42R (−0,19 $) | Test ok: Kauf, Stop und Verkauf klappen |
| 2 | LINK | breakout_1h | **nein** (0 von 4 Rückblicken) | gegen Trend | +0,08R / −0,75R | Stop | −1,23R (−1,64 $) | **Fehler**: gar kein Ausbruch |
| 3 | XRP | umkehr_4h | **nein** (1 von 3) | gegen Trend | +1,58R / −0,29R | Ziel | **+1,16R (+1,44 $)** | **Glück**: Gewinn ohne Signal |
| 4 | SOL | ruecksetzer_4h | **nein** (RSI fehlte) | gegen Trend | +0,18R / −0,24R | Stop | −1,13R (−2,97 $) | **Fehler**: Rücksetzer im Abwärtstrend |
| 5 | SOL | ruecksetzer_4h | **nein** (2 von 4) | gegen Trend | +0,47R / −0,80R | Stop | −1,25R (−3,57 $) | **Fehler**: gleicher Wert am selben Tag nochmal |
| 6 | LINK | ruecksetzer_4h | **nein** (2 von 4) | gegen Trend | +0,66R / −0,75R | Zeit | −0,66R (−1,68 $) | **Fehler** (war kurz im Plus) |
| 7 | BTC | ruecksetzer_4h | **nein** (kein Trend, kein Auslöser) | gegen Trend | **+1,29R** / −0,90R | Stop | −1,25R (−3,11 $) | **Fehler**: war deutlich im Plus, dann Stop |

**Das Hauptproblem:** Kein einziger Lern-Trade hatte ein volles Signal, und alle liefen gegen den Markt-Filter.
Der Bot hat „fast“-Signale gehandelt, und das ist in einem fallenden Markt Rauschen. 6 Trades, 1 Treffer, −4,4R.
Mit so wenigen Trades ist das noch kein Urteil über die Strategien, aber ein klares Urteil über die **Lern-Regel**.

### Offene Positionen (alte Regeln, laufen normal aus)
| Wert | Strategie | Volles Signal? | Markt-Filter | Bemerkung |
|---|---|---|---|---|
| PG | breakout_tag (Lern) | ja | gegen Trend | Zeitstop nach 5 Handelstagen |
| TSLA | breakout_tag (Lern) | ja | gegen Trend | Zeitstop nach 5 Handelstagen |
| DOGE | ruecksetzer_4h (Lern) | **nein** (Punkte nur 0,2) | gegen Trend | würde mit v3.2 nicht mehr gekauft |

### Schatten-Trades (Signale, die der Bot nicht genommen hat): 29 fertig, 8 Treffer, −14,7R
| Strategie | Trades | Treffer | Summe | Schnitt |
|---|---|---|---|---|
| breakout_1h | 19 | 7 | −6,4R | −0,33R |
| breakout_4h | 4 | 0 | −4,4R | −1,10R |
| ruecksetzer_4h | 5 | 1 | −3,0R | −0,59R |
| breakout_tag | 1 | 0 | −1,0R | −1,03R |

- **Der Markt-Filter hatte recht:** Die 20 Signale, die er gesperrt hat, hätten −13,1R gebracht. Ohne Filter wäre das Konto
  jetzt viel tiefer. Die übrigen 9 waren wegen der Pause nach 3 Verlusten gesperrt (−1,6R), und da war der Filter auch aus.
- **Beste Schatten-Trades:** #26 SOL ruecksetzer_4h +1,81R (Ziel) · #32 DOGE breakout_1h +1,71R (Ziel) · #10 DOGE breakout_1h
  +1,46R · #33 AVAX breakout_1h +0,74R. **Ehrlich:** einzelne Treffer gegen den Trend sind Zufall und kein Beweis.
- **Schlechteste:** #15/#16/#18 DOGE breakout_1h je −1,44R (3 Stops an einem Tag) · #29/#30/#31 BTC, ETH, SOL am 29.11.
  um 20:55 Wien **gleichzeitig** als Signal notiert und in derselben Stunde **alle drei** im Stop → Kryptos fallen meistens zusammen, das ist eine Wette, nicht drei.
- 19 Schatten-Trades laufen noch (vor allem Aktien-Tagessignale).

### Backtest (26.11., Jahre an Daten, Gebühren eingerechnet) – versteckter Teil
| Strategie | Trades | Schnitt | Urteil |
|---|---|---|---|
| umkehr_4h | 99 | **+0,06R** | schlägt 10/10 Zufalls-Kopien, aber beim Üben −0,12R → wackelig |
| ruecksetzer_tag | 715 | +0,03R | knapp über null |
| breakout_tag | 1219 | +0,02R | knapp über null, 63 % der Trades enden am 5-Tage-Zeitstop |
| ruecksetzer_4h | 78 | −0,11R | negativ |
| umkehr_tag | 184 | −0,12R | negativ |
| breakout_4h | 385 | −0,17R | negativ |
| breakout_1h | 1440 | −0,36R | stark negativ (Gebühren) |

Keine Strategie hat einen echten Vorteil. Die drei positiven sind so knapp über null, dass Kosten und Pech das auffressen.

### Was v3.2 deshalb ändert
1. **Lern-Trades nur mit vollem Signal + passendem Markt-Filter**, max. 2 gleichzeitig (1 Platz bleibt für geprüfte Trades).
2. **Nachzieh-Stop + 4 neue Strategien** (`breakout_tag_lauf`, `trend_tag`, `breakout_ktag`, `trend_ktag`): Gewinne laufen lassen
   statt nach 5 Tagen abschneiden. `trend_*` = Wunsch Jonas: Kurse, die **konstant** steigen (fallend über inverse ETFs SH/PSQ/BITI).
   Krypto nur noch mit Tageskerzen: weite Stops → Gebühren nur ca. 0,05R statt 0,25R.
3. **Noten:** Backtest + echte Signale bestimmen den Vorrang. Jetzt vorne: umkehr_4h, ruecksetzer_tag, breakout_tag.
   Pausiert: breakout_4h, breakout_1h, ruecksetzer_4h, umkehr_tag (nur noch Schatten).
4. **Max. 2 Krypto-Positionen** gleichzeitig (fallen meistens zusammen).
5. **Aktien-Stops** werden nach Börsenschluss für den nächsten Tag vorgemerkt (PG war am 01.12. 43 Min. ohne Stop).

### Ehrlich
- Mehr Trades machen den Bot nicht besser. Bessere Trades schon. Es wird jetzt **weniger** Lern-Trades geben, vor allem solange
  Bitcoin und SPY im Abwärtstrend sind (dann nur inverse ETFs, GLD, TLT).
- Ob die neuen Strategien wirklich besser sind, entscheidet der nächste Backtest. Normal handeln sie erst, wenn sie bestehen.
- +50 % im Monat schafft kein seriöser Bot. Realistisch ist erst mal: kleine, kontrollierte Verluste und nach ca. 30 Trades ein ehrliches Urteil.

### Ältere Tests (vor v3, nur zur Vollständigkeit)
- TradingView #1 (24.11.): BTC Short, Stop nach 1 Std. → −115 $ (Short zu nah am Tief).
- TradingView #2 (24.11.): BTC Short → Ziel +192,78 $ (Ziel brauchte 2 Std. Geduld).
- Vault-Bot v2 (26.11.): Test-Trade −0,10 $, danach abgeschaltet (Backtest 2023–2026: −18 %).

