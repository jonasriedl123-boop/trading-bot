# Versionen

Jede Änderung an `config.json` bekommt vorher eine Kopie hier (`python3 lernen.py speichern "Grund"`).
Wird es schlechter → `python3 lernen.py zurueck history/<datei>`.

| Datum | Datei | Grund |
|---|---|---|
| 2026-11-25 | v2-btc/ | Alter Bot: nur BTC/BITI, Setups L1/L2/S1, KI-Experiment (Backtest 2023–2026: −18 %) |
| 2026-11-26 | (config.json v3) | Umbau nach BOT-PLAN.md Teil B: viele Werte, Breakout + Rücksetzer + Umkehr, Lern-Trades |
| 2026-12-01 | config-2026-12-01-1724.json | vor v3.2 (Stand v3 ohne Änderungen): Nachzieh-Stop, Trend-Strategien, Noten, Lern-Trades nur echte Signale (Analyse 01.12.) |
| 2026-12-28 | config-2026-12-28-1655.json | vor v4 (Profi-Modus): rsi2_tag, alles andere nur Schatten, keine Lern-Trades, 6 × 0,5 % (FORSCHUNG.md) |
- v5 (31.12.2026): Gegentest: rsi2_tag nicht besser als Zufall -> nur Schatten. Neu: Kern-Depot (kern.py), 5 ETFs über dem 200-Tage-Schnitt, monatlich, je 17 %
- v5.1 (31.12.2026, Wunsch Jonas): dazu 1–3 winzige Tages-Trades pro Tag mit rsi2_tag (max. 2,5 % pro Trade, 6 gleichzeitig)
