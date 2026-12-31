#!/usr/bin/env python3
"""
Backtest nach BOT-PLAN Teil B 10 (Methode aus Video 1). Laeuft auf GitHub (braucht die Alpaca-Schluessel).
Die Regeln stehen vorher fest (config.json). Danach wird NICHT am Ergebnis gedreht.

  python3 backtest.py          -> Daten holen, alle Strategien testen, BACKTEST.md + daten/backtest_ergebnis.json

Methode:
  - 70 % der Zeit zum Ueben, die letzten 30 % versteckt. Bewertet wird nur der versteckte Teil.
  - Krypto ab 2021 (mit Crash-Jahr 2022), Aktien/ETFs ab 2016. Gebuehren: Krypto 0,25 %/Seite, Aktien 0,05 % Schlupf.
  - Einstieg zur Eroeffnung der Kerze NACH dem Signal, Stop zuerst wenn Stop und Ziel in derselben Kerze.
  - Markt-Filter wie im Bot (BTC bzw. SPY ueber 200-Tage-Schnitt).
  - Pruefungen: genug Trades, besser als Halten (Ertrag/Absturz), besser als 10 Zufalls-Zwillinge,
    max. 50 % Absturz, versteckt mind. halb so gut wie beim Ueben, Nachbar-Einstellungen gehen auch.
  - v4: Ertrag/Absturz kommt aus einer DEPOT-Simulation wie im Bot (max. 6 Positionen, 0,5 % Risiko, beste Signale
    zuerst, Bargeld begrenzt). Vorher wurden alle Trades nacheinander mit je 1 % gerechnet -> bei ~500 Werten sinnlos.
  - v4: Strategien mit werte = gross testen das grosse Universum (S&P 500 + Index-ETFs), die alten die alte Liste.
  - Laeuft automatisch, wenn strategien.py, backtest.py oder config.json auf GitHub geaendert werden.
"""
import bisect
import json
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import strategien as st

HIER = Path(__file__).resolve().parent
ERGEBNIS = HIER / "daten" / "backtest_ergebnis.json"
BERICHT = HIER / "BACKTEST.md"
RISIKO = 0.01          # nur fuer die alte Kennzahl "R nacheinander" (Info)
DEPOT = {"risiko": 0.005, "max_pos": 6, "max_anteil": 0.5, "start": 500.0, "max_neu_tag": 6,  # wie bot.py v4
         "verlust_pause": 3}  # HART: 3 Verluste in Folge -> 12 Std. Pause (blockiert die Kaeufe am selben Morgen)
GEBUEHR = {"krypto": 0.0025, "aktien": 0.0005}
NACHBARN = {  # je 2 Einstellungen nach oben/unten verschieben
    "breakout_tag": [("lookback", -10), ("lookback", 10), ("stop_atr", -0.25), ("stop_atr", 0.25)],
    "breakout_4h": [("min_stimmen", -0.2), ("min_stimmen", 0.2), ("stop_atr", -0.25), ("stop_atr", 0.25)],
    "breakout_1h": [("min_stimmen", -0.25), ("min_stimmen", 0.25), ("stop_atr", -0.25), ("stop_atr", 0.25)],
    "ruecksetzer_tag": [("rsi_max", -5), ("rsi_max", 5), ("stop_atr", -0.2), ("stop_atr", 0.2)],
    "ruecksetzer_4h": [("rsi_max", -5), ("rsi_max", 5), ("stop_atr", -0.2), ("stop_atr", 0.2)],
    "umkehr_tag": [("rsi_max", -5), ("rsi_max", 5), ("stop_atr", -0.2), ("stop_atr", 0.2)],
    "umkehr_4h": [("rsi_max", -5), ("rsi_max", 5), ("stop_atr", -0.2), ("stop_atr", 0.2)],
    "breakout_tag_lauf": [("lookback", -15), ("lookback", 15), ("nachzieh_atr", -1), ("nachzieh_atr", 1)],
    "trend_tag": [("tage", -30), ("tage", 30), ("nachzieh_atr", -1), ("nachzieh_atr", 1)],
    "breakout_ktag": [("min_stimmen", -0.25), ("min_stimmen", 0.25), ("nachzieh_atr", -1), ("nachzieh_atr", 1)],
    "trend_ktag": [("tage", -20), ("tage", 30), ("nachzieh_atr", -1), ("nachzieh_atr", 1)],
    "rsi2_tag": [("rsi_max", -5), ("rsi_max", 5), ("stop_atr", -0.5), ("stop_atr", 0.5)],
}


# ---------------- Daten ----------------
def lade_daten(cfg):
    import bot  # nur hier: braucht Internet + Schluessel
    now = datetime.now(timezone.utc)
    ende = now - timedelta(days=1)
    k_start, a_start = datetime(2021, 1, 1, tzinfo=timezone.utc), datetime(2016, 1, 1, tzinfo=timezone.utc)
    krypto = cfg["krypto"]
    aktien = cfg["aktien"] + cfg["neutral"] + cfg["invers_aktien"] + cfg["invers_krypto"]
    if any(x.get("werte") == "gross" for x in cfg["strategien"].values()):
        aktien = list(dict.fromkeys(aktien + bot.gross_werte(cfg)))
    d = {"krypto": {}, "aktien": {}}
    for art, tf in (("tag", "1Day"), ("4h", "4Hour"), ("1h", "1Hour")):
        d["krypto"][art] = bot.krypto_kerzen(krypto, tf, k_start, ende)
        print(f"Krypto {art}: " + ", ".join(f"{s} {len(v)}" for s, v in d["krypto"][art].items()), flush=True)
    d["krypto"]["ktag"] = d["krypto"]["tag"]  # Krypto-Tages-Strategien (v3.2) nutzen die gleichen Tageskerzen
    d["aktien"]["tag"] = bot.aktien_kerzen(aktien, a_start, ende)
    print("Aktien: " + ", ".join(f"{s} {len(v)}" for s, v in d["aktien"]["tag"].items()), flush=True)
    return d


# ---------------- Kennzahlen ----------------
def kennzahlen(trades, risiko=RISIKO):
    if not trades:
        return {"n": 0, "treffer": 0, "schnitt_r": 0, "summe_r": 0, "pf": 0, "ertrag": 0, "absturz": 0}
    rr = [t["r"] for t in sorted(trades, key=lambda t: t["aus_t"])]
    eq = hoch = 1.0
    dd = 0.0
    for r in rr:
        eq *= 1 + risiko * r
        hoch = max(hoch, eq)
        dd = max(dd, 1 - eq / hoch)
    g = sum(r for r in rr if r > 0)
    v = -sum(r for r in rr if r <= 0)
    return {"n": len(rr), "treffer": round(sum(r > 0 for r in rr) / len(rr), 3),
            "schnitt_r": round(sum(rr) / len(rr), 3), "summe_r": round(sum(rr), 1),
            "pf": round(g / v, 2) if v else 99.0, "ertrag": round(eq - 1, 4), "absturz": round(dd, 4)}


def halten(serien, ab):
    """Gleich verteilt kaufen und halten ab Zeitpunkt ab. Rueckgabe (Ertrag, groesster Absturz)."""
    normiert = []
    for k in serien.values():
        k = [x for x in k if x["t"] >= ab]
        if len(k) > 20:
            normiert.append({x["t"].date(): x["c"] / k[0]["c"] for x in k})
    if not normiert:
        return 0.0, 0.0
    tage = sorted(set().union(*[set(n) for n in normiert]))
    letzte = [1.0] * len(normiert)
    hoch, dd, wert = 1.0, 0.0, 1.0
    for t in tage:
        for j, n in enumerate(normiert):
            letzte[j] = n.get(t, letzte[j])
        wert = sum(letzte) / len(letzte)
        hoch = max(hoch, wert)
        dd = max(dd, 1 - wert / hoch)
    return round(wert - 1, 4), round(dd, 4)


def mar(ertrag, absturz):
    return ertrag / max(absturz, 0.02)


# ---------------- Markt-Filter ----------------
def filter_reihe(tageskerzen):
    """Liste (Schlusszeit, ueber SMA200?) fuer schnelle Abfrage."""
    if not tageskerzen:
        return [], []
    ind = st.vorberechnen(tageskerzen, lookbacks=())
    zeiten, werte = [], []
    for i, t in enumerate(ind["t"]):
        s = ind["sma200"][i]
        zeiten.append(t + timedelta(days=1))
        werte.append(None if s is None else ind["c"][i] > s)
    return zeiten, werte


def filter_reihe_20(tageskerzen):
    """v4: (Schlusszeit, Schluss hoeher als vor 20 Handelstagen?) - zweiter Markt-Filter fuer markt_20t."""
    if not tageskerzen:
        return [], []
    k = sorted(tageskerzen, key=lambda x: x["t"])
    zeiten = [x["t"] + timedelta(days=1) for x in k]
    werte = [None if i < 20 else k[i]["c"] > k[i - 20]["c"] for i in range(len(k))]
    return zeiten, werte


def filter_zu(reihe, zeitpunkt):
    zeiten, werte = reihe
    i = bisect.bisect_right(zeiten, zeitpunkt) - 1
    return werte[i] if i >= 0 else None


def erlaubt_fn(sym, cfg, f_btc, f_spy, stunden, f_spy20=None):
    def ok(t):
        jetzt = t + timedelta(hours=stunden)  # Signal am Schluss der Kerze
        if sym in cfg["krypto"]:
            return filter_zu(f_btc, jetzt) is True
        if sym in cfg["neutral"]:
            return True
        if sym in cfg["invers_aktien"]:
            return filter_zu(f_spy, jetzt) is False
        if sym in cfg["invers_krypto"]:
            return filter_zu(f_btc, jetzt) is False
        if f_spy20 is not None and filter_zu(f_spy20, jetzt) is not True:
            return False  # v4 markt_20t: Markt muss auch kurzfristig steigen
        return filter_zu(f_spy, jetzt) is True
    return ok


# ---------------- Test einer Strategie ----------------
def teste(name, s, serien, inds, cfg, f_btc, f_spy, gruppe, ueberlappend=False, f_spy20=None):
    art = st.ART[name]
    alle = []
    f20 = f_spy20 if s.get("markt_20t") else None
    for sym, k in serien.items():
        if sym not in inds or len(k) < 260:
            continue
        ohne = s.get("ohne_markt_filter") and gruppe == "aktien"  # v5.1, wie im Bot
        tr = st.simuliere(k, inds[sym], name, s, erlaubt=None if ohne else erlaubt_fn(sym, cfg, f_btc, f_spy, st.STUNDEN[art], f20),
                          gebuehr=GEBUEHR[gruppe], ueberlappend=ueberlappend)
        for t in tr:
            t["symbol"] = sym
        alle += tr
    return alle


def universum(name, s, cfg, daten_gruppe):
    """v4: werte = gross -> S&P 500 + Index-ETFs, sonst die alte Liste (wie im Bot: bot.werte_fuer)."""
    if st.GRUPPE[st.ART[name]] == "krypto":
        return daten_gruppe
    if s.get("werte") == "gross":
        erlaubt = set(cfg.get("sp500", [])) | set(cfg.get("index_etfs", []))
    else:
        erlaubt = set(cfg["aktien"] + cfg["neutral"] + cfg["invers_aktien"] + cfg["invers_krypto"])
    return {sym: k for sym, k in daten_gruppe.items() if sym in erlaubt}


def depot(trades, serien, gruppe, risiko=None, max_pos=None, max_anteil=None, start=None, max_neu_tag=None):
    """Depot-Simulation wie im Bot: Tag fuer Tag, beste Signale (staerke) zuerst, max. Positionen, Risiko pro Trade,
    Bargeld. Bewertung jeden Tag mit dem Schlusskurs (fuer den echten groessten Absturz). Rueckgabe Kennzahlen."""
    risiko = DEPOT["risiko"] if risiko is None else risiko
    max_pos = max_pos or DEPOT["max_pos"]
    max_anteil = max_anteil or DEPOT["max_anteil"]
    start = start or DEPOT["start"]
    max_neu_tag = max_neu_tag or DEPOT["max_neu_tag"]
    if not trades:
        return {"n": 0, "ertrag": 0.0, "absturz": 0.0, "jahr_ertrag": 0.0, "treffer": 0, "trades_jahr": 0}
    fee = GEBUEHR[gruppe]
    schluss = {sym: {x["t"]: x["c"] for x in k} for sym, k in serien.items()}
    t_min = min(t["ein_t"] for t in trades)  # fruehester Kauf ueber ALLE Werte (Liste ist nach Wert sortiert)
    tage = sorted({x["t"] for sym in {t["symbol"] for t in trades} for x in serien[sym] if t_min <= x["t"]})
    nach_ein = {}
    for t in trades:
        nach_ein.setdefault(t["ein_t"], []).append(t)
    cash, offen, fertig, kurve = start, {}, [], []
    hoch, absturz = start, 0.0
    serie, pausen = 0, 0  # Verluste in Folge (wie bot.trade_abschliessen), Tage mit Pause

    def verbuchen(p):
        nonlocal cash, serie
        cash += p["menge"] * p["aus"] * (1 - fee)
        fertig.append(p)
        verlust = (p["aus"] - p["ein"]) - fee * (p["ein"] + p["aus"]) <= 0
        serie = serie + 1 if verlust else 0
        return verlust
    letzte = max(t["aus_t"] for t in trades)
    for tag in tage:
        if tag > letzte and not offen:
            break
        mtm = cash + sum(p["menge"] * p["ein"] for p in offen.values())
        neu = 0
        pause = False
        for sym in [x for x, p in offen.items() if p["aus_t"] == tag and p.get("aus_wann") == "open"]:
            p = offen.pop(sym)  # Verkauf zur Eroeffnung -> Platz und Geld sind fuer Kaeufe heute wieder frei
            if verbuchen(p) and DEPOT.get("verlust_pause") and serie >= DEPOT["verlust_pause"]:
                pause = True  # wie live: 3. Verlust in Folge beim ersten Lauf -> 12 Std. keine Kaeufe
        pausen += pause
        mtm = cash + sum(p["menge"] * p["ein"] for p in offen.values())
        for t in sorted(nach_ein.get(tag, []), key=lambda x: -x.get("staerke", 0)):
            if len(offen) >= max_pos or neu >= max_neu_tag or pause:
                break
            if t["symbol"] in offen or t["ein"] <= t["stop"]:
                continue
            menge = min(mtm * risiko / (t["ein"] - t["stop"]), mtm * max_anteil / t["ein"], cash * 0.95 / t["ein"])
            if menge * t["ein"] < 5:
                continue
            cash -= menge * t["ein"] * (1 + fee)
            offen[t["symbol"]] = dict(t, menge=menge)
            neu += 1
        for sym in [x for x, p in offen.items() if p["aus_t"] == tag]:
            verbuchen(offen.pop(sym))
        wert = cash + sum(p["menge"] * schluss[x].get(tag, p["ein"]) for x, p in offen.items())
        kurve.append((tag, wert))
        hoch = max(hoch, wert)
        absturz = max(absturz, 1 - wert / hoch)
    jahre = max((kurve[-1][0] - kurve[0][0]).days / 365.25, 0.1)
    ende = kurve[-1][1]
    return {"n": len(fertig), "ertrag": round(ende / start - 1, 4), "absturz": round(absturz, 4),
            "jahr_ertrag": round((ende / start) ** (1 / jahre) - 1, 4),
            "treffer": round(sum(1 for p in fertig if p["aus"] > p["ein"]) / max(len(fertig), 1), 3),
            "trades_jahr": round(len(fertig) / jahre, 1), "pause_tage": pausen,
            "jahre": {str(j): round(v, 4) for j, v in _jahres_ertrag(kurve).items()}}


def _jahres_ertrag(kurve):
    """Ertrag pro Kalenderjahr aus der Depot-Kurve [(tag, wert), ...]."""
    out, jahr, basis, letzter = {}, kurve[0][0].year, kurve[0][1], kurve[0][1]
    for tag, wert in kurve:
        if tag.year != jahr:
            out[jahr] = letzter / basis - 1
            jahr, basis = tag.year, letzter
        letzter = wert
    out[jahr] = letzter / basis - 1
    return out


TREND_STRATEGIEN = ("rsi2_tag", "breakout_tag", "breakout_tag_lauf", "ruecksetzer_tag", "trend_tag")


def zwillinge(trades, serien, gruppe, anzahl=10, seed=42, inds=None, trend=False):
    """Zufalls-Zwillinge (v4, fair nach der zweiten Meinung): fuer JEDEN echten Trade ein zufaelliger Wert vom
    GLEICHEN Signal-Tag (also gleicher Markt-Filter, gleiche Marktlage), bei trend=True nur Werte, die an dem Tag auch
    ueber ihrem 200-Tage-Schnitt standen (gleiche Grundbedingung wie die Strategie). Kauf zur naechsten Eroeffnung,
    GENAU so lange im Markt wie der echte Trade. So misst der Test nur noch: waehlt die Strategie die besseren Werte
    und Zeitpunkte? (Frueher: beliebiger Tag + 1-2 Tage laenger im Markt -> mass vor allem den Markt-Filter.)
    Rueckgabe: Summen in % (Anteil)."""
    if not trades:
        return []
    tage = {t.get("sig_t") for t in trades if t.get("sig_t") is not None}
    kandidaten = {}
    for sym, k in serien.items():
        ind = inds.get(sym) if inds else None
        for i, x in enumerate(k):
            if x["t"] in tage and i + 1 < len(k):
                if trend and (ind is None or ind["sma200"][i] is None or ind["c"][i] <= ind["sma200"][i]):
                    continue
                kandidaten.setdefault(x["t"], []).append((sym, i))
    sums = []
    for z in range(anzahl):
        rnd = random.Random(seed + z)
        summe = 0.0
        for t in trades:
            pool = kandidaten.get(t.get("sig_t"))
            if not pool:
                continue
            sym, i = rnd.choice(pool)
            k = serien[sym]
            dauer = max(0, t["kerzen"] - 1)  # Kerzen von der Kauf-Kerze bis zur Verkaufs-Kerze
            if i + 1 + dauer >= len(k):
                continue
            e = k[i + 1]["o"]
            a = k[i + 1 + dauer]["o"] if t.get("aus_wann") == "open" else k[i + 1 + dauer]["c"]
            summe += (a - e) / e - GEBUEHR[gruppe] * 2
        sums.append(summe)
    return sums


def prozent_summe(trades, gruppe):
    return sum((t["aus"] - t["ein"]) / t["ein"] - GEBUEHR[gruppe] * 2 for t in trades)


def auswerten(daten, cfg, nur=None):
    f_btc = filter_reihe(daten["krypto"].get("tag", {}).get("BTC/USD"))
    f_spy = filter_reihe(daten["aktien"].get("tag", {}).get("SPY"))
    f_spy20 = filter_reihe_20(daten["aktien"].get("tag", {}).get("SPY"))
    ergebnis = {}
    for name, s in cfg["strategien"].items():
        if nur and name not in nur:
            continue
        art = st.ART[name]
        gruppe = st.GRUPPE[art]
        alle_serien = {sym: sorted(k, key=lambda x: x["t"]) for sym, k in daten[gruppe].get(art, {}).items() if k}
        serien = universum(name, s, cfg, alle_serien)
        if not serien:
            ergebnis[name] = {"bestanden": False, "grund": "keine Daten"}
            continue
        inds = {sym: st.vorberechnen(k) for sym, k in serien.items()}
        t0 = min(k[0]["t"] for k in serien.values())
        t1 = max(k[-1]["t"] for k in serien.values())
        schnitt = t0 + (t1 - t0) * 0.7
        alle = teste(name, s, serien, inds, cfg, f_btc, f_spy, gruppe, f_spy20=f_spy20)
        ueben = [t for t in alle if t["ein_t"] < schnitt]
        test = [t for t in alle if t["ein_t"] >= schnitt]
        ku, kt = kennzahlen(ueben), kennzahlen(test)
        # Depot: alle Signale (auch ueberlappende pro Wert) - das Depot nimmt nur, was frei ist (wie der Bot)
        dep = teste(name, s, serien, inds, cfg, f_btc, f_spy, gruppe, ueberlappend=True, f_spy20=f_spy20)
        du = depot([t for t in dep if t["ein_t"] < schnitt], serien, gruppe)
        dv = depot([t for t in dep if t["ein_t"] >= schnitt], serien, gruppe)
        # Halten im versteckten Teil (nur normale Werte, ohne inverse ETFs)
        hold_serien = {x: k for x, k in alle_serien.items()
                       if x in (cfg["krypto"] if gruppe == "krypto" else cfg["aktien"])}
        h_ertrag, h_absturz = halten(hold_serien, schnitt)
        # Zufalls-Zwillinge im versteckten Teil
        echt = prozent_summe(test, gruppe)
        zw = zwillinge(test, serien, gruppe, inds=inds, trend=name in TREND_STRATEGIEN)
        geschlagen = sum(echt > x for x in zw)
        # Nachbar-Einstellungen
        nachbarn = []
        for key, delta in NACHBARN.get(name, []):
            s2 = dict(s)
            s2[key] = round(float(s2[key]) + delta, 3)
            if key == "min_stimmen":
                s2[key] = min(1.0, max(0.2, s2[key]))
            tn = [t for t in teste(name, s2, serien, inds, cfg, f_btc, f_spy, gruppe, f_spy20=f_spy20)
                  if t["ein_t"] >= schnitt]
            nachbarn.append({"aenderung": f"{key} {delta:+g}", **kennzahlen(tn)})
        nb_ok = sum(1 for n in nachbarn if n["n"] > 0 and n["schnitt_r"] > 0)
        jahre = {}
        for t in alle:
            jahre.setdefault(t["ein_t"].year, []).append(t)
        krit = {
            "mind. 20 Trades (versteckt)": kt["n"] >= 20,
            "Gewinn nach Gebühren (versteckt)": kt["schnitt_r"] > 0,
            "versteckt mind. halb so gut wie Üben": ku["schnitt_r"] > 0 and kt["schnitt_r"] >= 0.5 * ku["schnitt_r"],
            "besser als Halten (Ertrag/Absturz, Depot)": mar(dv["ertrag"], dv["absturz"]) > mar(h_ertrag, h_absturz),
            "besser als Zufall (≥ 8 von 10 Zwillingen)": geschlagen >= 8,
            "max. 50 % Absturz (Depot)": dv["absturz"] <= 0.5 and du["absturz"] <= 0.5,
            "Nachbar-Einstellungen gehen auch (≥ 3 von 4)": nb_ok >= 3,
        }
        ergebnis[name] = {
            "bestanden": all(krit.values()), "kriterien": krit, "gruppe": gruppe, "werte": len(serien),
            "zeitraum": f"{t0:%Y-%m-%d} bis {t1:%Y-%m-%d}, versteckt ab {schnitt:%Y-%m-%d}",
            "ueben": ku, "versteckt": kt, "depot_ueben": du, "depot_versteckt": dv,
            "halten_versteckt": {"ertrag": h_ertrag, "absturz": h_absturz},
            "zwillinge": {"echt_prozent": round(echt, 3), "zufall_prozent": [round(x, 3) for x in zw],
                          "geschlagen": geschlagen},
            "nachbarn": nachbarn, "jahre": {str(j): kennzahlen(v) for j, v in sorted(jahre.items())},
            "ausstiege": {g: sum(1 for t in alle if t["grund"] == g)
                          for g in ("Ziel", "Stop", "Nachzieh-Stop", "Zeit", "Regel")},
        }
        print(f"{name}: bestanden={ergebnis[name]['bestanden']} | versteckt {kt} | Depot {dv} | Zwillinge "
              f"{geschlagen}/10 | Nachbarn {nb_ok}/4", flush=True)
    return ergebnis


def bericht(ergebnis, cfg):
    now = datetime.now(timezone.utc)
    zeilen = [f"# Backtest {cfg.get('version', 'v3')} (Methode aus Video 1)", "",
              f"Erstellt: {now:%d.%m.%Y %H:%M} UTC · Regeln aus `config.json` (vorher festgeschrieben) · "
              f"1 % Risiko pro Trade · Gebühren eingerechnet", "",
              "| Strategie | Bestanden | Versteckt: Trades · Schnitt · PF | Depot versteckt: pro Jahr · Absturz · "
              "Trades/Jahr · Treffer | Üben: Schnitt | Halten (versteckt) | Zufall geschlagen | Nachbarn ok |",
              "|---|---|---|---|---|---|---|---|"]
    for name, e in ergebnis.items():
        if "versteckt" not in e:
            zeilen.append(f"| {name} | ❌ | {e.get('grund', '')} | | | | |")
            continue
        v, u, h = e["versteckt"], e["ueben"], e["halten_versteckt"]
        nb = sum(1 for n in e["nachbarn"] if n["n"] > 0 and n["schnitt_r"] > 0)
        dv = e.get("depot_versteckt") or {}
        zeilen.append(f"| {name} | {'✅' if e['bestanden'] else '❌'} | {v['n']} · {v['schnitt_r']:+.2f}R · "
                      f"{v['pf']} | {dv.get('jahr_ertrag', 0):+.1%} · {dv.get('absturz', 0):.1%} · "
                      f"{dv.get('trades_jahr', 0):.0f} · {dv.get('treffer', 0):.0%} | {u['schnitt_r']:+.2f}R ({u['n']}) | "
                      f"{h['ertrag']:+.1%} / −{h['absturz']:.0%} | {e['zwillinge']['geschlagen']}/10 | {nb}/4 |")
    gut = [n for n, e in ergebnis.items() if e.get("bestanden")]
    zeilen += ["", "## Ehrlich in 3 Zeilen", ""]
    if gut:
        zeilen.append(f"- Den Zufall (und alle anderen Prüfungen) schlagen: **{', '.join(gut)}**. Nur die handeln normal.")
    else:
        zeilen.append("- **Keine** Strategie besteht alle Prüfungen. Mit Geld handeln dann nur Strategien in `freigegeben` "
                      "(v4: rsi2_tag), solange dieser Backtest nicht klar dagegen ist (Schnitt ≤ 0 oder < 6/10 Zufall).")
    schlecht = [n for n in ergebnis if n not in gut]
    zeilen.append(f"- Nicht bestanden (handeln nur, wenn in `freigegeben`): {', '.join(schlecht) or '–'}.")
    zeilen.append("- Vergangenheit ≠ Zukunft. Bestanden heißt nur: wahrscheinlich kein reines Glück.")
    zeilen += ["", "## Details pro Strategie", ""]
    for name, e in ergebnis.items():
        if "kriterien" not in e:
            continue
        zeilen += [f"### {name} ({e['zeitraum']})", ""]
        zeilen += [f"- {'✅' if ok else '❌'} {k}" for k, ok in e["kriterien"].items()]
        zeilen.append(f"- Jahre: " + " · ".join(f"{j}: {k['n']} Tr. {k['summe_r']:+.1f}R" for j, k in e["jahre"].items()))
        zeilen.append(f"- Nachbarn: " + " · ".join(f"{n['aenderung']}: {n['schnitt_r']:+.2f}R ({n['n']})"
                                                     for n in e["nachbarn"]))
        zeilen.append(f"- Ausstiege: {e['ausstiege']} · Zwillinge (Summe %): echt {e['zwillinge']['echt_prozent']:+.2f} "
                      f"vs Zufall {e['zwillinge']['zufall_prozent']}")
        for teil in ("depot_ueben", "depot_versteckt"):
            dd = e.get(teil) or {}
            if dd.get("jahre"):
                zeilen.append(f"- {teil.replace('_', ' ').title()} (max. {DEPOT['max_pos']} Positionen, "
                              f"{DEPOT['risiko']:.1%} Risiko): " + " · ".join(f"{j}: {x:+.1%}" for j, x in dd["jahre"].items()))
        zeilen.append("")
    zeilen += ["## Vereinfachungen", "",
               "- Jede Strategie einzeln. „Schnitt R“ = alle Signale; „Depot“ = so, wie der Bot handelt (max. 6 Positionen, "
               "0,5 % Risiko, beste Signale zuerst, Bargeld begrenzt, Absturz mit Tages-Schlusskursen).",
               "- Aktien-Daten mit Split-Anpassung, ohne Dividenden. Inverse ETFs (SH, PSQ, BITI) nur mit eigenen Kursen.",
               "- Die KI-Ampel kann man nicht rückwirkend testen.", ""]
    BERICHT.write_text("\n".join(zeilen), encoding="utf-8")


def main():
    cfg = json.loads((HIER / "config.json").read_text(encoding="utf-8"))
    daten = lade_daten(cfg)
    ergebnis = auswerten(daten, cfg)
    ERGEBNIS.parent.mkdir(exist_ok=True)
    ERGEBNIS.write_text(json.dumps({"erstellt": datetime.now(timezone.utc).isoformat(), "version": cfg.get("version"),
                                    "strategien": ergebnis}, indent=1, ensure_ascii=False, default=str) + "\n",
                        encoding="utf-8")
    bericht(ergebnis, cfg)
    print("Fertig:", {n: e.get("bestanden") for n, e in ergebnis.items()})


if __name__ == "__main__":
    sys.exit(main())
