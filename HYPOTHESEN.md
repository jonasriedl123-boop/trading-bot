# Vermutungen (vor jeder Änderung aufschreiben)

Regel: Vor einer Änderung hier eintragen „Wenn ich X ändere, wird Y besser“. Nach 20 Trades prüfen, ob es gestimmt hat.
Max. 1 Änderung pro Woche. Stimmt es nicht → zurückdrehen (`python3 lernen.py zurueck history/<datei>`).

| Datum | Vermutung (Wenn … dann …) | Geändert (alt → neu) | Prüfen nach | Ergebnis |
|---|---|---|---|---|
| 26.11.2026 | Wenn die besten 1–2 Strategien (nach Lern-/Schatten-Trades) live laufen, sind sie nach 20 Trades im Schnitt > 0R, obwohl der Backtest sie nicht bestanden hat | Sonntag 29.11.: `freigegeben` + `risiko_normal` 0.01 → 0.005 | 20 normale Trades | offen |
| 01.12.2026 | Wenn Lern-Trades nur echte Signale mit passendem Markt-Filter nehmen, ist ihr Schnitt nach 20 Trades besser als −0,73R (bisher) | `lern_nur_echte_signale` neu: true | 20 Lern-Trades | offen |
| 01.12.2026 | Wenn der Stop nachzieht statt fester Ziel/Zeitstop, ist der Schnitt pro Trade höher (Backtest versteckt: `breakout_tag_lauf` > `breakout_tag` +0,02R) | neue Strategie `breakout_tag_lauf` | nächster Backtest + 20 Trades | offen |
| 01.12.2026 | Wenn Strategien nach Noten (Backtest + live) Vorrang bekommen, ist der Live-Schnitt aller Trades nach 30 Trades > 0R | `noten.py` neu | 30 Trades | offen |
| 09.12.2026 | Wenn BITI/SETH bei fallendem Bitcoin echt gehandelt werden, sind sie nach 10 Trades im Schnitt > 0R | `freigegeben_werte` BITI, SETH | 10 Trades | offen |
| 09.12.2026 | Wenn der Stop ab +1R auf den Einstieg geht, gibt es weniger Trades, die erst im Plus und dann ≤ −1R enden | `gewinn_sichern_r` 1.0 | 20 Trades | offen |
| 21.12.2026 | Wenn Kauf-am-Hoch-Strategien (breakout_tag, breakout_tag_lauf, breakout_4h, trend_tag) nur Schatten sind, ist der Schnitt der echten Trades nach 15 Trades > −0,3R (bisher −0,78R). Zurück, wenn die Ausbruchs-Schatten nach 15 neuen Ø > +0,2R machen | `nur_schatten` + 4 Strategien, `max_pro_branche` 1 | 15 Trades | offen |
| 28.12.2026 | Wenn der Bot nur noch `rsi2_tag` mit Geld handelt (6 × 0,5 %), ist er nach 30 Trades seit v4 unterm Strich im Plus, Treffer ≥ 55 % und besser als 8/10 Zufalls-Kopien. Wenn nach 30 Trades Schnitt ≤ 0 → nicht auf Echtgeld, Ursache suchen | v4 (siehe ERKENNTNISSE) | 30 Trades seit v4 | offen |
