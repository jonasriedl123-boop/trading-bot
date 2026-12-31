# v5.1 (31.12.2026): kleine Tages-Trades (Wunsch Jonas: 1–3 am Tag)

`rsi2_tag` handelt wieder, aber winzig: höchstens 2,5 % vom Konto pro Trade, max. 6 gleichzeitig (die 15 %, die das Kern-Depot frei lässt),
max. 3 Käufe am Tag, ohne Markt-Filter. Gedacht zum **Lernen**, ein Vorteil gegenüber Zufall ist nicht bewiesen (siehe v5).
| Test nur für diesen Teil (Wirkung aufs ganze Konto) | Trades pro Tag | pro Jahr | Absturz |
|---|---|---|---|
| 400 MidCaps, nie benutzt, 2008–2026, 0,05 % Kosten | 1,4 | +1,4 % | 7,8 % |
| gleich, 0,15 % Kosten | 1,4 | −0,4 % | 14,5 % |
| S&P 500, 2019–2026, 0,05 % Kosten (eher zu gut) | 1,5 | +4,0 % | 5,3 % |

An rund 97 von 100 Tagen gibt es ein Signal. Sind alle 6 Plätze voll oder ist Verlust-Pause, kommt an dem Tag kein Trade. Kern-Depot und
Tages-Trades zusammen sind nicht getestet: der Absturz kann dadurch über 15 % gehen.

---

# Forschung für v5 (31.12.2026): Gegentest und neue Kern-Strategie

**Kurz:** `rsi2_tag` (v4) ist bei Firmen, die beim Bauen nicht benutzt wurden, **nicht besser als Zufall**. Darum bekommt sie kein
Geld mehr. Das Geld bekommt eine einfache, 2007 veröffentlichte Regel: 5 breite ETFs, nur über dem 200-Tage-Schnitt, 1x im Monat.

## Gegentest `rsi2_tag` (Kurse von Yahoo, angepasst, echter Bot-Code, Depot wie im Bot, 0,05 % pro Seite)
| Werte (nie benutzt) | Zeitraum | pro Jahr | Absturz | schlägt Zufalls-Kopien |
|---|---|---|---|---|
| 400 S&P-MidCap-400-Firmen | 2008–2026 | +1,0 % | 12,5 % | 46 von 100 |
| 591 S&P-SmallCap-600-Firmen | 2008–2026 | +0,2 % | 22,8 % | 72 von 100 |
| S&P 500, neue Tage | 10.10.–30.12.2026 | −1,2 % (aufs Jahr) | 2,3 % | 14 von 100 |
| Kontrolle: S&P 500 wie beim Bauen | 2019–Okt. 2026 | +5,1 % | 8,5 % | 100 von 100 |

Mit 0,15 % Kosten pro Seite: MidCap −2,0 %, SmallCap −2,5 % pro Jahr. Auch hier fehlen pleite gegangene Firmen, echt wäre es eher schlechter.

## Kern-Depot (`kern.py`): SPY, EFA, IEF, GLD, VNQ
Regel von Mebane Faber („A Quantitative Approach to Tactical Asset Allocation“, 2007, https://ssrn.com/abstract=962461).
Geändert: Gold statt Rohstoffe, 200 Tage statt 10 Monate, je 17 % statt 20 % (damit der Absturz unter 15 % bleibt).
| Depot | 2008–2026 pro Jahr | Absturz | Sharpe | 2017–2026 pro Jahr | Absturz |
|---|---|---|---|---|---|
| **Kern, je 17 %** | +4,2 % | 14,8 % | 0,64 | +5,0 % | 10,2 % |
| Kern mit Rohstoffen statt Gold, je 20 % | +4,2 % | 16,8 % | 0,54 | +5,4 % | 9,3 % |
| SPY nur über 200 Tagen | +8,4 % | 25,9 % | 0,70 | +7,5 % | 25,9 % |
| SPY einfach halten | +10,9 % | 51,9 % | 0,62 | +14,3 % | 33,7 % |

Gegentest der Regel an 19 Länder-ETFs: Absturz bei 19 von 19 kleiner (Schnitt 36 % statt 63 %), Ertrag rund 1 % pro Jahr niedriger.
Mit 0,15 % Kosten: +4,1 % statt +4,2 %. Bargeld ist mit 0 % Zinsen gerechnet.

**Vor echtem Geld klären:** Steuern, und ob man diese US-ETFs aus Österreich überhaupt kaufen darf (oft nur die EU-Gegenstücke).

**Ehrlich:** Die Regel macht **weniger Absturz, nicht mehr Gewinn** als SPY halten. Minus-Jahre: 2008 −8 %, 2015 −4 %, 2018 −3 %,
2022 −9 %. Die Auswahl der Werte und der Anteil von 17 % wurden nach dem Anschauen der Ergebnisse gewählt. Bei 480 $ sind 4 % rund 20 $ im Jahr.

---

# Forschung für v4 (28.12.2026)

Warum der Bot ab v4 so handelt, wie er handelt. Kurz: **Rücksetzer im Aufwärtstrend kaufen** (`rsi2_tag`) war die
einzige Strategie, die in **26 Jahren** Daten in **jedem** Zeitraum Zufalls-Käufe geschlagen hat.

## Daten und Methode
- **499 heutige S&P-500-Aktien**, Tageskurse 03.01.2000 bis 09.10.2026 (angepasst für Splits/Dividenden),
  öffentlicher Datensatz `sandhyasatish/sp500-stock-history` (Hugging Face). Markt-Filter im Test: gleichgewichteter
  Index aller Aktien statt SPY (SPY war nicht im Datensatz).
- **Depot wie im Bot:** 500 $ Start, max. 6 Positionen, 0,5 % Risiko pro Trade (Stop-Abstand), max. 6 neue pro Tag,
  Bargeld begrenzt, beste Signale zuerst, 0,05 % Schlupf pro Seite. Kauf zur Eröffnung nach dem Signal.
- **Ehrlich getrennt:** Üben 2001–2015, Prüfen 2016–2026. Am Ende 4 Zeiträume einzeln. Jede Einstellung wurde auch mit
  Nachbar-Einstellungen geprüft. Vergleich mit 10 **Zufalls-Zwillingen** (gleiche Regeln, aber zufälliger Einstieg).
- Danach mit dem **echten Bot-Code** (`strategien.py`, `backtest.py`) nachgerechnet → gleiche Aussage.

## Regeln `rsi2_tag` (Larry Connors, „Short Term Trading Strategies That Work“, 2008 – mit Änderungen)
| | Regel |
|---|---|
| Kauf | Schluss **über dem 200-Tage-Schnitt** und **RSI(2) unter 15** (2–3 Tage gefallen) |
| Markt | SPY über dem 200-Tage-Schnitt **und** höher als vor 20 Handelstagen (`markt_20t`) |
| Rangliste | `(10 − RSI2)/10 + 5 × (Kurs/SMA200 − 1)` → tiefer Rücksetzer **und** starker Trend zuerst |
| Verkauf | Sobald ein Tag **über dem 5-Tage-Schnitt** schließt → Verkauf zur Eröffnung danach (`ausstieg: regel`) |
| Stop | 3 × ATR(14) unter dem Kauf (Notbremse – trifft nur ca. 8 % der Trades) |
| Zeitstop | nach 10 Handelstagen |
| Werte | ca. 500 S&P-500-Aktien + SPY, QQQ, IWM, DIA (`werte: gross`) |

## Ergebnisse (Depot, 0,5 % Risiko, max. 6 Positionen)
| Zeitraum | pro Jahr | größter Absturz | Sharpe | Zufalls-Zwillinge |
|---|---|---|---|---|
| 2001–2010 | +7,5 % | 5,9 % | 1,10 | geschlagen |
| 2011–2018 | +7,2 % | 10,4 % | 1,03 | geschlagen |
| 2019–2024 | +9,2 % | 7,0 % | 1,45 | geschlagen |
| **2025–Okt. 2026** | **+0,3 %** | 6,1 % | 0,05 | – |

Echter Bot-Code (`backtest.py`, 2001–2026, versteckter Teil ab 01/2019, **mit** der harten 3-Verluste-Pause):
**+6,7 % pro Jahr, max. Absturz 8,4 %, 66 % Treffer, ca. 285 Trades pro Jahr (≈ 5–6 pro Woche)**, schlägt **10/10**
faire Zufalls-Kopien (gleicher Tag, nur Aktien über dem 200-Tage-Schnitt, gleich lange im Markt), Nachbarn 4/4.
Jahre: 2019 +7,5 % · 2020 +15,5 % · 2021 +13,3 % · 2022 −6,3 % · 2023 +10,9 % · 2024 +10,4 % · 2025 −0,7 % ·
2026 (bis 09.10.) +1,9 %. Mit Daten erst ab 2016 (wie auf GitHub): versteckt ab 07/2023 +5,2 %/Jahr, 9/10 faire Zwillinge.

## Was getestet und NICHT übernommen wurde
| Idee | Ergebnis |
|---|---|
| Kauf-Limit 0,5 ATR unter dem Schluss | sieht gut aus, aber realistisch gerechnet (Order ohne Fill belegt den Platz) schlechter |
| Verkauf schon bei Berührung des 5-Tage-Schnitts | steigt zu früh aus, deutlich schlechter |
| Nur 50–150 große Werte statt 500 | weniger Auswahl → schlechter (mehr Werte = bessere Signale) |
| Rangliste nur „tiefster RSI2“ | gut bis 2018, schlecht 2019–2026 (kauft fallende Messer) → Mischung genommen |
| Filter gegen Kurslücken (News/Zahlen) | hilft 2025/26, schadet in allen anderen Zeiträumen |
| Alte Ausbruchs-/Trend-Strategien auf 500 Aktien | 2025/26 auch im Minus, zusammen mit rsi2 schlechter (blockieren Plätze wochenlang) |
| Ohne Markt-Filter | mehr Absturz in Krisen (2008) |

## Ehrlich
- **Heutige** S&P-500-Mitglieder: Firmen, die pleite gingen oder rausflogen, fehlen → die Zahlen sind eher **zu gut**.
  Darum zählt vor allem der Vergleich mit dem Zufall (gleicher Fehler auf beiden Seiten).
- **2025/26 war schwach** (ca. ±0 %). Niemand weiß, ob die alte Stärke zurückkommt. Darum: erst 30 Trades mit
  Spielgeld (goal.yaml).
- In Boom-Jahren ist **einfach Halten besser** (2019–2026 viel mehr Ertrag, aber auch viel größere Abstürze). Der Bot
  zielt auf: besser als Zufall, kleine Abstürze, viele kleine Gewinne.
- Mit 0,5 % Risiko pro Trade ist der Bot im Schnitt nur zu ca. 40 % investiert → **kleine Beträge** (bei 480 $ ca.
  +30 $ pro Jahr, wenn es läuft wie früher).

## Zweite Meinung (unabhängiger Claude, 28.12.2026) – was sie gefunden hat
- **Behoben:** Läufe vor Börsenstart haben die Signale des Tages weggeworfen (bei 6 Positionen) · Kauf ohne Fill =
  Signal weg · Verkauf wurde nach 20 s storniert, Trade trotzdem gebucht · Asset-Fehler konnte die Stop-Verwaltung
  blockieren · Noten hätten `rsi2_tag` nach einer schlechten Woche abgeschaltet · Rangliste live ≠ getestet
  (Noten/KI-Faktoren) · Kurse ohne Dividenden-Anpassung · IEX-Wechsel bei Überlast · zwei Aktien-Klassen einer Firma ·
  Zufalls-Zwillinge zu leicht · 3-Verluste-Pause fehlte im Backtest.
- **Ehrlich (bleibt):** Mit heutigen S&P-Mitgliedern und einer Rangliste, die nach dem Anschauen der Ergebnisse gewählt
  wurde, sind die Zahlen wahrscheinlich **zu gut**. Realistisch: **ca. 0–5 % pro Jahr** bei 0,5 % Risiko
  (bei 480 $ also ca. 0–25 $ im Jahr). 2025/26 kein klarer Vorsprung gegenüber fairem Zufall.
- **Echtgeld-Regel:** „30 Trades im Plus“ schafft auch eine Strategie ohne Vorteil in ca. 50 % der Fälle.
  Empfehlung: mind. 100 Trades bzw. 3 Monate, live ≈ Backtest, keine verpassten Stops/Ausstiege. (Entscheidet Jonas.)
- **Offen:** Käufe kommen im Schnitt ca. 50 Min. nach der Eröffnung (GitHub-Zeitplan) → kostet etwas. Lösung wäre ein
  externer Wecker (z. B. cron-job.org) – braucht einen GitHub-Schlüssel von Jonas.

## Fehler in der alten Prüfung (behoben in v4)
- **Zufalls-Zwillinge** waren 1–2 Tage länger im Markt als die echten Trades und von beliebigen Tagen → sie maßen
  vor allem den Markt-Filter. Jetzt: gleicher Signal-Tag, nur Werte über dem 200-Tage-Schnitt, gleich lange im Markt.
- **Ertrag/Absturz** wurde gerechnet, als ob alle Trades nacheinander mit je 1 % liefen → bei 500 Werten sinnlos.
  Jetzt Depot-Simulation wie im Bot (`backtest.depot`).
