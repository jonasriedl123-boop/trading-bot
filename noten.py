#!/usr/bin/env python3
"""
Noten fuer Strategien und Werte (v3.2): Was hat bisher am besten funktioniert? -> bekommt Vorrang.
Reine Rechnung ohne Internet -> gleich im Bot, im Bericht und in den Tests.

Idee (wie ein Lehrer, der nicht nach einer einzigen Pruefung urteilt):
  - Vorwissen = Backtest (versteckter Teil). Er zaehlt wie K_STRATEGIE Trades.
  - Dazu kommen alle ECHTEN Signale aus dem Live-Betrieb: Trades mit vollem Signal + Schatten-Trades,
    bei denen der Markt-Filter gepasst hat (nur so wuerde der Bot sie wirklich handeln).
  - Erwartung = (K x Backtest-Schnitt + Summe live) / (K + Anzahl live)  -> ein Gluecks- oder Pech-Trade
    wirft die Note nicht sofort um, viele gute oder schlechte Trades verschieben sie aber deutlich.
  - Gewicht in der Rangliste = 1 + 4 x Erwartung (0,25 ... 2,0). Erwartung unter GRENZE -> Strategie pausiert
    (nur noch Schatten-Trades), bis neue Daten sie wieder ueber die Grenze heben.
  - Werte (Coins/Aktien) bekommen eine kleine Note (max. +-15 %), stark gebremst, weil wenige Trades pro Wert
    fast nur Zufall sind.
"""

K_STRATEGIE = 30     # Backtest zaehlt wie 30 Trades
MIN_BT_TRADES = 20   # Backtest erst ab 20 Trades als Vorwissen nutzen
K_WERT = 10          # Bremse fuer Werte-Noten
GRENZE = -0.10       # Erwartung darunter -> keine Lern-/normalen Trades mehr, nur Schatten
NICHT_ZAEHLEN = ("START", "MANUELL", "news_tipp")


def _clip(x, a, b):
    return max(a, min(b, x))


def _zahl(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def volles_signal(trade):
    """Hatte der Trade ein volles Signal? Neue Trades haben die Spalte 'signal', alte nur den Info-Text."""
    sig = (trade.get("signal") or "").strip()
    if sig:
        return sig == "ja"
    info = trade.get("info") or ""
    return bool(info) and " nein" not in info and " 0/" not in info


def ergebnisse(trades, schatten):
    """(strategie, wert, r) aller echten Signale, die der Bot so auch handeln wuerde."""
    out = []
    for t in trades:
        r = _zahl(t.get("r"))
        if r is None or t.get("strategie") in NICHT_ZAEHLEN or not volles_signal(t):
            continue
        f = (t.get("filter") or "").strip()
        if f == "nein" or (not f and t.get("trend") == "AB"):  # alte Zeilen ohne Spalte: trend AB = gegen den Filter
            continue
        out.append((t["strategie"], t["symbol"], r))
    for s in schatten:
        r = _zahl(s.get("r"))
        if r is None or s.get("status") in ("offen", "", "doppelt") or s.get("strategie") in NICHT_ZAEHLEN:
            continue
        # alte Schatten-Zeilen haben keine Spalte 'filter': damals war der Markt-Filter immer aus (BTC + SPY
        # unter dem 200-Tage-Schnitt) -> nicht zaehlen. Das sind Beweise fuer den Filter, nicht fuer die Strategie.
        if (s.get("filter") or "").strip() != "ja":
            continue
        out.append((s["strategie"], s["symbol"], r))
    return out


def berechnen(trades, schatten, backtest, strategien):
    """
    trades/schatten: Zeilen aus den CSV-Dateien. backtest: dict name -> Ergebnis (aus backtest_ergebnis.json).
    strategien: Namen aus config.json. Rueckgabe {"strategien": {...}, "werte": {...}}.
    """
    daten = ergebnisse(trades, schatten)
    noten = {}
    for name in strategien:
        bt = (backtest.get(name) or {}).get("versteckt") or {}
        vor = float(bt.get("schnitt_r") or 0.0) if int(bt.get("n") or 0) >= MIN_BT_TRADES else 0.0
        rr = [r for s, _, r in daten if s == name]
        e = (K_STRATEGIE * vor + sum(rr)) / (K_STRATEGIE + len(rr))
        noten[name] = {"backtest_r": round(vor, 3), "backtest_n": int(bt.get("n") or 0), "live_n": len(rr),
                       "live_summe_r": round(sum(rr), 2), "erwartung_r": round(e, 3),
                       "gewicht": round(_clip(1 + 4 * e, 0.25, 2.0), 2), "ok": e > GRENZE}
    werte = {}
    for sym in sorted({w for _, w, _ in daten}):
        rr = [r for _, w, r in daten if w == sym]
        e = sum(rr) / (K_WERT + len(rr))
        werte[sym] = {"n": len(rr), "summe_r": round(sum(rr), 2), "erwartung_r": round(e, 3),
                      "gewicht": round(_clip(1 + e, 0.85, 1.15), 3)}
    return {"strategien": noten, "werte": werte}


def gewicht(noten, strategie, symbol):
    """Faktor fuer die Rangliste: Strategie-Note x Werte-Note."""
    s = (noten.get("strategien") or {}).get(strategie, {}).get("gewicht", 1.0)
    w = (noten.get("werte") or {}).get(symbol, {}).get("gewicht", 1.0)
    return s * w


def strategie_ok(noten, strategie):
    return (noten.get("strategien") or {}).get(strategie, {}).get("ok", True)


def urteil(t):
    """Kurz-Urteil pro fertigem Trade: Koennen / Glueck / Pech / Fehler (mit Grund in einfachen Worten)."""
    r = _zahl(t.get("r")) or 0.0
    mfe = _zahl(t.get("mfe_r")) or 0.0
    grund = t.get("grund") or ""
    if t.get("strategie") == "START":
        return "Test (nur Technik)"
    voll = volles_signal(t)
    gegen_filter = (t.get("filter") or "").strip() == "nein" or (
        not (t.get("filter") or "").strip() and t.get("trend") == "AB")
    if not voll:
        return "Glück: Gewinn ohne volles Signal" if r > 0 else "Fehler: kein volles Signal"
    if gegen_filter:
        return "Glück: Gewinn gegen den Markt-Trend" if r > 0 else "Fehler: gegen den Markt-Trend gekauft"
    if r > 0 and (grund.startswith("Ziel") or grund.startswith("Nachzieh") or grund == "Regel"):
        return "Können: Plan ging auf"
    if r > 0:
        return "Glück: im Plus über Zeit-Ausstieg"
    if mfe >= 1.0:
        return "Pech: war schon +1R im Plus, dann zurück"
    return "Pech: normaler Verlust nach Regeln"
