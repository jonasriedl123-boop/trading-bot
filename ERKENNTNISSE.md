# Erkenntnisse & Regel-Änderungen

## Lern-Regeln (fix) – Details in WISSEN.md Abschnitt 8
- Max. **1** Wert in `config.json` pro Woche ändern, vorher `python3 lernen.py speichern "Grund"` und Vermutung in `HYPOTHESEN.md`.
- Ein Setup erst feinjustieren, wenn es **≥ 20 Trades** hat.
- Setup abschalten, wenn es nach **≥ 15 Trades** im Schnitt **< −0,3R netto** liegt.
- Jede Änderung hier eintragen (Datum, alt → neu, Grund). Wird es danach schlechter → zurück.
- Harte Grenzen (`bot.py` → `HART`) ändert nur Jonas.

## Regel-Änderungen
| Datum | Was | alt → neu | Grund |
|---|---|---|---|
| 25.11.2026 | Start (v1) | – | Bot zieht vom Laptop auf GitHub um |
| 25.11.2026 | v2: Setup S1 (BITI), KI-Ampel, Experiment, Prognosen | – | Jonas will auch auf fallende Kurse setzen und messen, ob sich KI lohnt. **Experiment startet hier.** |
| 26.11.2026 | **v3: Umbau nach BOT-PLAN.md Teil B** | nur BTC/BITI → ~45 Werte; L1/L2/S1 → Breakout/Rücksetzer/Umkehr + Markt-Filter; max. 1 → 3 Positionen; Lern-Trades, Start-Trade, Schatten für alle Signale, ntfy | v2 hat im Backtest 2023–2026 −18 % gemacht und tagelang nicht gehandelt. Alter Code + Daten in `history/v2-btc/`. |
| 26.11.2026 | Backtest v3: **keine** Strategie besteht | – | Bot macht nur Lern-Trades. |
| 26.11.2026 | Lern-Trades 1 → bis zu 3 pro Tag (10/15/20 Uhr), neue Option `freigegeben` | – | Wunsch Jonas: am Wochenende mit wenig Einsatz lernen, ab Montag 30.11. die besten 1–2 Strategien (aus Lern- + Schatten-Trades + Backtest) mit 0,5 % Risiko handeln. Nach 20 Trades prüfen. |
| 26.11.2026 | `breakout_1h` → `nur_schatten` | echt → nur Schatten | Backtest −0,36R/Trade, 0,5 % Krypto-Gebühr frisst kleine 1h-Bewegungen. Wunsch Jonas: im Schatten weiter testen und am Sonntag anschauen. |
| 26.11.2026 | KI-Ampel `beobachten` (News-Chancen) | neu | Wunsch Jonas: morgens auch Chancen suchen. Bonus +0,1 in der Rangliste + Schatten-Trade `news_tipp`. Sonntag prüfen, ob die Tipps etwas bringen. || 01.12.2026 | **v3.2 (Umbau nach Analyse, Wunsch Jonas)** – mehrere Änderungen auf einmal wie bei v3, darum wird ab hier neu gemessen | siehe unten | Analyse aller Trades in `ANALYSEN.md` |
| 01.12.2026 | v3.2: Lern-Trades nur mit **vollem Signal + passendem Markt-Filter**, max. 2 gleichzeitig | jedes „fast“-Signal → nur echte | 6 Lern-Trades, keiner mit vollem Signal, alle gegen den Filter → 1 Treffer, −4,4R. Gefilterte Schatten-Signale: 20 Trades −13,1R → der Filter hatte recht. |
| 01.12.2026 | v3.2: **Nachzieh-Stop** + neue Strategien `breakout_tag_lauf`, `trend_tag`, `breakout_ktag`, `trend_ktag` | neu | Backtest `breakout_tag`: 63 % der Trades endeten am 5-Tage-Zeitstop → Gewinner zu früh abgeschnitten. Trade #7 war +1,29R im Plus und endete −1,25R. Trend = Wunsch Jonas („Kurse, die konstant steigen/fallen“). Handeln normal erst nach bestandenem Backtest. |
| 01.12.2026 | v3.2: **Noten** (`noten.py`) – Backtest + echte Signale bestimmen Vorrang, Erwartung < −0,10R → pausiert | `gewicht` fest → automatisch | Wunsch Jonas: bessere Strategien bevorzugen. Pausiert ab Start: `breakout_4h`, `breakout_1h`, `ruecksetzer_4h`, `umkehr_tag` (Backtest negativ). |
| 01.12.2026 | v3.2: Aktien-Stops (Bruchteile) werden **nach Börsenschluss für den nächsten Tag vorgemerkt** | Lücke ab 15:30 → keine | PG war am 01.12. 43 Min. ohne Stop (Stop erst 16:13 Wien gesetzt). |
| 09.12.2026 | **v3.3 (Analyse + Wunsch Jonas)** – mehrere Änderungen, ab hier neu messen | siehe unten | Analyse 09.12.: Konto 483,72 $ (−3,3 %), 10 Lern-Trades 2 Treffer |
| 09.12.2026 | v3.3: TSLA gesperrt | – → `gesperrte_werte: [TSLA]` | 0 von 10 Schatten gewonnen (−15,7R), echter Trade −1,65R (Wochenend-Lücke: Stop 389,92, verkauft 371) |
| 09.12.2026 | v3.3: `freigegeben_werte` BITI + SETH (neu), handeln trotz Backtest/Note | nur Schatten → echt | BITI wird mit Aktien-Regeln getestet; BITI-Schatten: #83 +1,98R, offene alle im Plus. BTC fällt seit Wochen |
| 09.12.2026 | v3.3: ganze Stücke für Werte ohne Bruchteile, wenn 1 Stück ≤ 2 % Risiko | Lern-Trade scheitert → 1 Stück | „BITI: keine Bruchteile möglich“ 3× (07./08.12.) |
| 09.12.2026 | v3.3: `gewinn_sichern_r` 1.0 – ab +1R Stop auf Einstieg + Gebühr (auch Bracket per PATCH) | – → 1.0 | DOGE #8 +2,25R → −1,19R, BTC #7 +1,29R → −1,25R |
| 09.12.2026 | v3.3: Schatten pro Wert + Strategie nur 1× offen; 51 alte doppelte als `doppelt` markiert (zählen nicht) | – | PG 16×, MA 11×, V 9× gleichzeitig offen → Statistik verzerrt |
| 17.12.2026 | **v3.4 (Fehler-Fix, Strategie gleich)**: Aktien-Stop nur bei offener Börse nachziehen; Stop, der gerade storniert wird, nicht nochmal löschen; Fehler bei einem Wert stoppt nicht mehr den ganzen Lauf | Absturz → überspringen | 12.–14.12. ist jeder Lauf abgestürzt („order pending cancel“ beim BITI-Stop, Börse zu) → Bot war das ganze Wochenende aus, auch für Krypto. Am 17.12. nochmal um 07:56. |
| 17.12.2026 | **v3.5 (Wunsch Jonas)**: Lern-Trades bis 4×/Tag (10/14/18/21 Uhr), max. 3 offen, auch gegen den Markt-Filter und während der Verlust-Pause; weiter nur volle Signale + halbes Risiko | 3×/Tag, nur mit Filter → 4×/Tag ohne Filter | Bot hat seit 09.12. kaum gehandelt, Test soll weitergehen. Achtung: Schatten gegen den Filter waren −22R → genau beobachten. |
| 21.12.2026 | **v3.6 (Analyse + Wunsch Jonas)**: breakout_tag, breakout_tag_lauf, breakout_4h, trend_tag → `nur_schatten` | echt/Lern → nur Schatten | Schatten seit 26.11.: diese 4 = 54 Trades, 6 Treffer, −47R (breakout_tag 20 Trades Ø −0,76R → Lern-Regel „≥15 Trades, < −0,3R“; breakout_tag_lauf hat dieselbe Einstiegs-Regel; trend_tag 0 von 11). Echt: SETH, SH, TSLA, MA, V = alle Kauf-am-Hoch. Umkehr/Rücksetzer Tag: Ø −0,26R bis +1,6R. Ausnahme zur 1-pro-Woche-Regel, weil Jonas es ausdrücklich will. |
| 21.12.2026 | v3.6: `max_pro_branche` 1 + `branchen` (neu, Code in `branche_voll`) | – → max. 1 Position pro Branche | V + MA am 18.12. gleichzeitig gekauft = gleiche Wette (beide Bezahl-Firmen). |
| 28.12.2026 | **v4 „Profi-Modus“ (Wunsch Jonas: Experiment beendet, nur noch Bewährtes)** – großer Umbau, ab hier neu messen (`v4_start`) | siehe unten | Forschung mit 26 Jahren Kursdaten → `FORSCHUNG.md` |
| 28.12.2026 | v4: neue Strategie `rsi2_tag` (Rücksetzer im Aufwärtstrend, ca. 500 S&P-500-Aktien + Index-ETFs), in `freigegeben` | – → einzige Strategie mit Geld | 2001–2026: schlägt Zufall 10/10 in jedem Zeitraum, ca. +7 %/Jahr, max. Absturz ca. 7–10 % (Depot, 0,5 % Risiko). Ehrlich: 2025/26 ca. ±0 %. |
| 28.12.2026 | v4: alle alten Strategien + Krypto → `nur_schatten`, `max_krypto_positionen` 0, `freigegeben_werte` [] | echt → nur Schatten | Jonas: nur Aktien + ETFs mit Geld. Alte Strategien bestehen den Backtest nicht, Krypto 1 von 7 im Plus (−14 $). |
| 28.12.2026 | v4: Lern-Trades aus (`lern_zeiten_wien` [], `max_lern_positionen` 0), alte Lern-Positionen werden verkauft (`lern_positionen_schliessen`), kein Start-Trade | 4/Tag → 0 | Jonas: Experiment beendet. Lern-Trades: 11 Trades, −16 $. |
| 28.12.2026 | v4: **HART `max_positionen` 3 → 6**, `risiko_normal` 0,01 → 0,005 | Gesamtrisiko gleich (6 × 0,5 % = 3 × 1 %) | Jonas hat zugestimmt (mehr Trades zum Lernen, mehr Streuung). |
| 28.12.2026 | v4: Backtest rechnet Ertrag/Absturz als Depot (wie der Bot), Zufalls-Zwillinge gleich lange im Markt, läuft automatisch bei Änderungen | Fehler behoben | Alte Rechnung war bei 500 Werten sinnlos bzw. gab dem Zufall 1–2 Tage Vorsprung. |
| 28.12.2026 | v4: `goal.yaml` Echtgeld frühestens nach **30 Trades seit v4, unterm Strich im Plus** (statt 100) | 100 → 30 | Jonas (28.12.): „Ab 30 Trades im Plus“. Und nur, wenn er es ausdrücklich sagt. Zweite Meinung: zu schwach (Glück schafft das in ~50 %) → Empfehlung 100 Trades / 3 Monate, Jonas entscheidet. |
| 28.12.2026 | v4: 12 Fixes nach der **zweiten Meinung** (unabhängiger Claude), u. a. Signale vor Börsenstart nicht mehr wegwerfen, Verkäufe nie stornieren, faire Zufalls-Zwillinge, 3-Verluste-Pause im Backtest | Details `FORSCHUNG.md` | Review 28.12.2026 |

## Lektionen
- 01.12.: Lern-Trades auf „fast“-Signale gegen den Trend = Rauschen handeln. Markt-Filter hat 20 schlechte Signale (−13,1R) richtig gesperrt.
- 01.12.: Krypto-Gebühren (0,5 % hin+zurück) kosten pro Trade ca. 0,25R – bei engen Stops frisst das den Vorteil. Krypto darum nur noch mit Tageskerzen (weite Stops → ca. 0,05R).
- 01.12.: Feste 5-Tage-Zeitstops schneiden Gewinner ab. Trend-Strategien brauchen einen Nachzieh-Stop.
- 09.12.: Gewinne wurden wieder hergegeben (2 Trades > +1R endeten im Stop) → Gewinn sichern.
- 09.12.: Aktien-Stops schützen nicht vor Lücken über Nacht/Wochenende (TSLA).
- 09.12.: Sonntags-Lernen und KI-Ampel liefen seit 26.11. nicht (keine Wochen-Rückblicke, Ampel abgelaufen).
- 21.12.: In einem Markt ohne klaren Trend (BTC −24 %, SPY seitwärts) scheitern Ausbrüche: Kauf am Hoch = Stop. Rücksetzer/Umkehr halten sich besser.
- 21.12.: Markt-Filter allein hilft bei Aktien nicht (Schatten mit Filter Ø −1,29R, ohne Ø −0,78R) – das Problem ist die Strategie, nicht der Filter.
- 21.12.: Stop-Ausstiege kosten im Schnitt −1,23R statt −1R (Lücken über Nacht/Wochenende, TSLA, SETH).
- 28.12.: Bis v3.6 hat keine Strategie im Backtest den Zufall sicher geschlagen. Live: 12 Trades, 25 % Treffer, −22 $.
  Krypto (Gebühren 0,5 % pro Trade) und Kauf-am-Hoch waren die größten Verlierer.
- 28.12.: Rücksetzer im Aufwärtstrend kaufen hat in 26 Jahren in jedem Zeitraum besser als Zufall funktioniert – aber
  nur mit vielen Werten (Auswahl) und nicht als Rettung in jedem Jahr (2025/26 ca. ±0 %).
- 28.12.: „Lern-Trades“ gegen den Filter = bezahltes Rauschen. Lernen geht auch ohne Geld: Schatten-Trades.
_(Claude trägt jeden Sonntag ein, was die Trades gezeigt haben)_

## Wochen-Rückblicke
_(neueste oben)_

### 21.–27.12.2026 (Sonntags-Lauf am 28.12., danach v4)
- Konto 484,57 $ (−3,1 % seit 26.11.; BTC halten −20,8 %, SPY +3,3 %)
- Echt: BITI +0,47R (Nachzieh-Stop). Offen: MA, V (Stop über Einstieg), COST
- Schatten 58: Krypto-Breakouts 1h/4h −20,6R (Filter richtig), umkehr_tag 7/7 +8R (gesamt 10/10, aber Backtest 10 Jahre
  −0,12R → Glück der Phase)
- v3.5: nur 3 Lern-Trades, alle offen → Plätze blockiert, kein Urteil
- Bot-Läufe seit 26.12. nur 4–5×/Tag (GitHub-Zeitplan), keine Fehler
- Änderung: v4 (siehe oben, Wunsch Jonas)

### 14.–20.12.2026 (nachgeholt am 21.12., Sonntags-Lauf hat nichts eingetragen)
- Konto 480,92 $ (−3,8 % seit 26.11.; BTC halten −24 %, SPY +1,5 %)
- Echte Trades: SETH −1,32R, SH −1,00R (beide Stop), neu offen: MA, V (trend_tag, Lern), BITI weiter offen (+10 %)
- Gesamt 11 Trades, 18 % Treffer, −24 $. Schatten 154 Trades −57,8R, davon Kauf-am-Hoch-Strategien −47R
- Letzte Tage (17.–20.12.) Schatten Ø +0,28R → Markt wird ruhiger
- Änderung: v3.6 (siehe oben). Prüfen nächsten Sonntag: macht der Bot noch genug Lern-Trades? Wenn Ausbrüche in den Schatten wieder klar Plus machen (≥ 15 Trades Ø > +0,2R) → wieder freischalten.
