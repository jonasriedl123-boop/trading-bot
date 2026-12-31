> **v5 (31.12.2026):** Das meiste Geld hat das Kern-Depot (`kern.py`): SPY, EFA, IEF, GLD, VNQ, je 17 %, nur über dem 200-Tage-Schnitt, 1x im Monat. v5.1: dazu 1–3 winzige Tages-Trades (`rsi2_tag`, je max. 2,5 %) zum Lernen. Alles andere sind Schatten-Trades. Warum: `FORSCHUNG.md`. Nur Spielgeld.

# Trading-Bot v4 „Profi-Modus“ (Alpaca Paper)

Bot von Jonas. Handelt **nur Spielgeld** (Alpaca Paper, 500 $). Läuft auf GitHub alle 30 Min., Laptop kann aus sein.
Stand: **[BERICHT.md](BERICHT.md)** · Warum so: **[FORSCHUNG.md](FORSCHUNG.md)** · Backtest: **[BACKTEST.md](BACKTEST.md)** ·
alter Plan: [BOT-PLAN.md](BOT-PLAN.md)

## Was er macht (seit v4, 28.12.2026)
- Mit Geld nur **eine** Strategie, die sich in 26 Jahren bewährt hat: **`rsi2_tag`** = Rücksetzer im Aufwärtstrend kaufen
  (Aktie über dem 200-Tage-Schnitt, 2–3 Tage gefallen), verkaufen, sobald sie sich erholt (Schluss über dem
  5-Tage-Schnitt). Stop 3 ATR, max. 10 Tage. Ca. **500 S&P-500-Aktien** + SPY/QQQ/IWM/DIA → ca. 5–6 Trades pro Woche.
- **Max. 6 Positionen mit je 0,5 % Risiko**, beste Signale zuerst (tiefer Rücksetzer + starker Trend).
- Markt-Filter: nur kaufen, wenn SPY über dem 200-Tage-Schnitt **und** höher als vor 20 Tagen ist.
- **Alles andere läuft als Schatten-Trade** (ohne Geld): alte Ausbruchs-/Trend-Strategien, Krypto. So lernt er weiter.
- **Keine Lern-Trades mehr** (Experiment beendet). Echtes Geld frühestens nach **30 Trades seit v4 im Plus** und nur,
  wenn Jonas es ausdrücklich sagt (`goal.yaml`).
- Meldet jeden Kauf/Verkauf, Fehler und abends eine Zeile aufs Handy (**ntfy**).

## Wer macht was
| Wer | Wann | Was |
|---|---|---|
| 🤖 `bot.py` | alle 30 Min. (GitHub Actions) | Daten, Signale, Kaufen/Verkaufen, Stops prüfen, Schatten-Trades, Meldungen |
| 🧠 Claude – KI-Ampel | (aktuell keine geplante Aufgabe → Bot handelt nur nach Regeln) | News + US-Termine → `daten/ki_ampel.json` (GRÜN/GELB/ROT, Sperrzeiten) |
| 🧠 Claude – Lernen | jeden Sonntag | `lernen.py`, Trades erklären, max. 1 Änderung in `config.json`, Kopie in `history/` |
| 🧪 `backtest.py` | automatisch bei Änderungen an Strategien/Einstellungen (oder von Hand: Actions → Backtest) | prüft, welche Strategien den Zufall schlagen (Depot wie im Bot) |

## Dateien
| Datei | Was |
|---|---|
| `bot.py` / `strategien.py` | Bot / Strategien + Indikatoren (gleicher Code wie im Backtest) |
| `FORSCHUNG.md` | v4: Tests mit 26 Jahren Kursdaten – was funktioniert, was nicht, ehrliche Grenzen |
| `noten.py` | Noten für Strategien und Werte (Backtest + echte Signale) und Kurz-Urteil pro Trade |
| `config.json` | Einstellungen, die das Lernen langsam verbessert |
| `goal.yaml` | Ziel-Datei (Messlatte) |
| `BERICHT.md` / `JOURNAL.md` / `ANALYSEN.md` | Stand / jeder Trade / Claudes Erklärung |
| `LERNEN.md` / `HYPOTHESEN.md` / `ERKENNTNISSE.md` | Wochen-Analyse / Vermutungen / Änderungen + Rückblicke |
| `history/` | jede alte Version (zurückdrehen möglich) |
| `daten/` | Zustand, Trades, Schatten, Protokoll, Lebenszeichen, KI-Ampel |
| `test_strategien.py`, `test_bot.py` | Tests mit Fake-Kursen und Fake-Alpaca |
| `BOT_AKTIV.txt` | `ja` = darf kaufen, `nein` = **Not-Aus** |

## Von Hand starten
GitHub → **Actions** → **Trading-Bot** → **Run workflow** → `pruefen` (nur anschauen) / `lauf` / `stats`

## Not-Aus
`BOT_AKTIV.txt` auf `nein` → keine neuen Käufe (offene Positionen werden weiter mit Stop verwaltet).
Ganz aus: Actions → Trading-Bot → **⋯** → **Disable workflow**.

## Harte Grenzen (nie ändern ohne Jonas, stehen in `bot.py` → `HART`)
Nur Paper (`PA…`) · kein Hebel · max. 2 % Risiko (v4: 0,5 % pro Trade) · immer Stop · max. 6 Positionen (v4, Jonas 28.12.), 1 pro Wert ·
Tag −3 % → Stopp · 3 Verluste in Folge → 12 Std. Pause · nach Verlust 2 Std. nicht denselben Wert · Konto < 425 $ → Notbremse.

## Geheimes
Alpaca-Schlüssel und ntfy-Kanal stehen **nur** in GitHub → Settings → Secrets (`APCA_API_KEY_ID`, `APCA_API_SECRET_KEY`, `NTFY_TOPIC`).
Das Repo ist öffentlich → nie in eine Datei schreiben.
