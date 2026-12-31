"""
Strategien + Indikatoren. Reine Rechnungen ohne Internet -> gleich im Bot und im Backtest, testbar mit Fake-Kursen.

Kerzen: Liste von dicts {t, o, h, l, c, v}, nur FERTIGE Kerzen, alt -> neu.
vorberechnen() rechnet alle Indikatoren einmal. Wert an Stelle i nutzt nur Kerzen 0..i (keine Zukunfts-Daten).
signal(name, ind, i, s) bewertet die Kerze i mit den Einstellungen s (aus config.json -> strategien -> name).
"""
from collections import deque

# Welche Strategie auf welchen Kerzen und fuer welche Werte laeuft
ART = {"breakout_tag": "tag", "ruecksetzer_tag": "tag", "umkehr_tag": "tag",
       "breakout_4h": "4h", "ruecksetzer_4h": "4h", "umkehr_4h": "4h", "breakout_1h": "1h",
       # v3.2: Gewinne laufen lassen (Nachzieh-Stop) + "Kurs steigt konstant" (Trend)
       "breakout_tag_lauf": "tag", "trend_tag": "tag", "breakout_ktag": "ktag", "trend_ktag": "ktag",
       # v4 (28.12.2026): Ruecksetzer im Aufwaertstrend kaufen (RSI 2 nach Connors), getestet 2001-2026, siehe FORSCHUNG.md
       "rsi2_tag": "tag"}
# tag = Aktien/ETFs (Tageskerzen), ktag = Krypto-Tageskerzen, 4h/1h = Krypto
GRUPPE = {"tag": "aktien", "ktag": "krypto", "4h": "krypto", "1h": "krypto"}
STUNDEN = {"tag": 24, "ktag": 24, "4h": 4, "1h": 1}


# ---------------- Indikatoren ----------------
def sma(x, n):
    out, s = [None] * len(x), 0.0
    for i, v in enumerate(x):
        s += v
        if i >= n:
            s -= x[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


def ema(x, n):
    out = [None] * len(x)
    if len(x) < n:
        return out
    e = sum(x[:n]) / n
    out[n - 1] = e
    a = 2 / (n + 1)
    for i in range(n, len(x)):
        e = a * x[i] + (1 - a) * e
        out[i] = e
    return out


def rsi(c, n=14):
    out = [None] * len(c)
    if len(c) <= n:
        return out
    g = v = 0.0
    for i in range(1, n + 1):
        d = c[i] - c[i - 1]
        g += max(d, 0)
        v += max(-d, 0)
    g, v = g / n, v / n
    out[n] = 100.0 if v == 0 else 100 - 100 / (1 + g / v)
    for i in range(n + 1, len(c)):
        d = c[i] - c[i - 1]
        g = (g * (n - 1) + max(d, 0)) / n
        v = (v * (n - 1) + max(-d, 0)) / n
        out[i] = 100.0 if v == 0 else 100 - 100 / (1 + g / v)
    return out


def atr(h, l, c, n=14):
    out = [None] * len(c)
    if len(c) <= n:
        return out
    tr = [h[0] - l[0]] + [max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])) for i in range(1, len(c))]
    a = sum(tr[1:n + 1]) / n
    out[n] = a
    for i in range(n + 1, len(c)):
        a = (a * (n - 1) + tr[i]) / n
        out[i] = a
    return out


def roll(x, n, groesstes=True):
    """Max (oder Min) der letzten n Werte INKLUSIVE i. O(n) mit deque."""
    out, dq = [None] * len(x), deque()
    for i, v in enumerate(x):
        while dq and ((x[dq[-1]] <= v) if groesstes else (x[dq[-1]] >= v)):
            dq.pop()
        dq.append(i)
        if dq[0] <= i - n:
            dq.popleft()
        if i >= n - 1:
            out[i] = x[dq[0]]
    return out


def vorberechnen(kerzen, lookbacks=(10, 12, 20, 24, 30, 40, 48, 55, 72)):
    o = [k["o"] for k in kerzen]
    h = [k["h"] for k in kerzen]
    l = [k["l"] for k in kerzen]
    c = [k["c"] for k in kerzen]
    v = [float(k.get("v") or 0) for k in kerzen]
    ind = {"t": [k["t"] for k in kerzen], "o": o, "h": h, "l": l, "c": c, "v": v,
           "sma5": sma(c, 5), "sma20": sma(c, 20), "sma50": sma(c, 50), "sma200": sma(c, 200), "ema20": ema(c, 20),
           "rsi": rsi(c), "rsi2": rsi(c, 2), "atr": atr(h, l, c), "vavg20": sma(v, 20),
           "max_h": {}, "max_c": {}, "min_l": {}}
    for n in sorted(set(lookbacks)):
        ind["max_h"][n] = roll(h, n)
        ind["max_c"][n] = roll(c, n)
        ind["min_l"][n] = roll(l, n, groesstes=False)
    return ind


def _clip(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def _vor(reihe, i):
    """Wert der Reihe bei i-1 (Hoch/Tief der VORHERIGEN n Kerzen, ohne die aktuelle)."""
    return reihe[i - 1] if i >= 1 else None


def trend_reihe(ind, n, jahr_kerzen=252):
    """
    'Konstanter Trend' (Momentum nach Clenow): lineare Regression von log(Schluss) ueber die letzten n Kerzen.
    Rueckgabe je Kerze: (Jahres-Steigung, R2) oder None. R2 nahe 1 = Kurs laeuft sehr gleichmaessig.
    Nur Kerzen 0..i -> keine Zukunfts-Daten. Wird pro ind und n einmal gerechnet (Cache).
    """
    cache = ind.setdefault("_trend", {})
    if (n, jahr_kerzen) in cache:
        return cache[(n, jahr_kerzen)]
    import math
    y = [math.log(x) if x and x > 0 else None for x in ind["c"]]
    xm = (n - 1) / 2
    sxx = sum((x - xm) ** 2 for x in range(n))
    out = [None] * len(y)
    for i in range(n - 1, len(y)):
        w = y[i - n + 1:i + 1]
        if None in w:
            continue
        ym = sum(w) / n
        sxy = sum((x - xm) * (v - ym) for x, v in enumerate(w))
        syy = sum((v - ym) ** 2 for v in w)
        b = sxy / sxx
        r2 = (sxy * sxy) / (sxx * syy) if syy > 0 else 0.0
        out[i] = (math.exp(b * jahr_kerzen) - 1, r2)
    cache[(n, jahr_kerzen)] = out
    return out


# ---------------- Signale ----------------
def signal(name, ind, i, s):
    """
    Rueckgabe dict: signal (bool), staerke (0..1), nah (0..1, wie knapp dran - fuer Lern-Trades),
    atr, rsi, info (Text). None, wenn zu wenig Daten.
    """
    name = s.get("wie", name)  # z. B. breakout_tag_lauf: Einstieg wie breakout_tag, nur anderer Ausstieg
    c, o, h, l = ind["c"], ind["o"], ind["h"], ind["l"]
    a, r = ind["atr"][i], ind["rsi"][i]
    if a is None or r is None or a <= 0 or i < 3:
        return None
    basis = {"atr": a, "rsi": round(r, 1), "preis": c[i]}
    typ = name.split("_")[0]

    if typ == "breakout" and name.endswith("_tag"):
        n = int(s.get("lookback", 55))
        hoch, sma200 = _vor(ind["max_c"].get(n) or roll(c, n), i), ind["sma200"][i]
        if hoch is None or sma200 is None:
            return None
        sig = c[i] > hoch and c[i] > sma200
        nah = _clip(1 - (hoch - c[i]) / (2 * a)) * (1.0 if c[i] > sma200 else 0.5)
        return {**basis, "signal": sig, "staerke": 1.0 if sig else 0.0, "nah": 1.0 if sig else nah,
                "info": f"Schluss {c[i]:.2f} vs {n}-Tage-Hoch {hoch:.2f}, SMA200 {sma200:.2f}"}

    if typ == "breakout":  # Krypto 4h/1h: mehrere Rueckblicke stimmen ab
        lbs = [int(x) for x in s.get("lookbacks", [10, 20, 30, 40, 55])]
        stimmen, nahs = 0, []
        for n in lbs:
            hoch = _vor(ind["max_h"].get(n) or roll(h, n), i)
            if hoch is None:
                return None
            stimmen += c[i] > hoch
            nahs.append(_clip(1 - (hoch - c[i]) / (2 * a)))
        anteil = stimmen / len(lbs)
        sig = anteil >= float(s.get("min_stimmen", 0.4))
        return {**basis, "signal": sig, "staerke": anteil, "nah": max(anteil, sum(nahs) / len(nahs) * 0.8),
                "stimmen": f"{stimmen}/{len(lbs)}", "info": f"Breakout {stimmen}/{len(lbs)} Rueckblicke"}

    if typ == "ruecksetzer":  # Ruecksetzer im Aufwaertstrend
        e20 = ind["ema20"][i]
        if name.endswith("_tag"):
            ref = ind["sma200"][i]
            trend = ref is not None and c[i] > ref
        else:
            ref = ind["sma50"][i]
            trend = ref is not None and e20 is not None and e20 > ref and c[i] > ref
        if ref is None or e20 is None or None in ind["rsi"][i - 2:i + 1]:
            return None
        pull = min(l[i - 2:i + 1]) <= e20 + float(s.get("ema_toleranz_atr", 0.3)) * a
        rsi_ok = min(ind["rsi"][i - 2:i + 1]) < float(s.get("rsi_max", 45))
        trig = c[i] > o[i] and c[i] > h[i - 1]
        teile = [trend, pull, rsi_ok, trig]
        sig = all(teile)
        return {**basis, "signal": sig, "staerke": 0.7 if sig else 0.0, "nah": sum(teile) / 4,
                "info": "Trend {} Ruecklauf {} RSI {} Ausloeser {}".format(*["ja" if x else "nein" for x in teile])}

    if typ == "umkehr":  # Ueberverkauft-Umkehr: Fall unter altes Tief, Schluss wieder darueber
        n = int(s.get("lookback", 20))
        tief_reihe = ind["min_l"].get(n) or roll(l, n, groesstes=False)
        ref, s20 = (tief_reihe[i - 2] if i >= 2 else None), ind["sma20"][i]
        if ref is None or s20 is None or None in ind["rsi"][i - 2:i + 1]:
            return None
        gedehnt = (min(ind["rsi"][i - 2:i + 1]) < float(s.get("rsi_max", 30))
                   or c[i] < s20 - float(s.get("abstand_atr", 2.5)) * a)
        sweep = min(l[i - 1], l[i]) < ref
        zurueck = c[i] > ref and c[i] > o[i]
        teile = [gedehnt, sweep, zurueck]
        sig = all(teile)
        return {**basis, "signal": sig, "staerke": 0.6 if sig else 0.0, "nah": sum(teile) / 3,
                "info": "ueberverkauft {} unter Tief {} zurueck {}".format(*["ja" if x else "nein" for x in teile])}

    if typ == "trend":  # Kurs steigt KONSTANT (gleichmaessig) -> mitlaufen. Inverse ETFs = Markt faellt konstant.
        n = int(s.get("tage", 60))
        tr = trend_reihe(ind, n, int(s.get("jahr_kerzen", 252)))[i]
        s50, s200, e20 = ind["sma50"][i], ind["sma200"][i], ind["ema20"][i]
        if tr is None or s50 is None or s200 is None or e20 is None:
            return None
        jahr, r2 = tr
        teile = [jahr >= float(s.get("min_jahr", 0.3)),          # mind. +30 %/Jahr Tempo
                 r2 >= float(s.get("min_r2", 0.6)),              # gleichmaessig, nicht zackig
                 c[i] > s50 > s200,                               # Trend auf allen Ebenen
                 c[i] - e20 <= float(s.get("max_abstand_atr", 2.0)) * a]  # nicht hinterherrennen
        sig = all(teile)
        wert = jahr * r2
        return {**basis, "signal": sig, "staerke": _clip(0.5 + wert) if sig else 0.0, "nah": sum(teile) / 4,
                "info": f"Trend {jahr:+.0%}/Jahr, Gleichmaessig R2 {r2:.2f}, "
                        "Tempo {} Gleichm. {} Ebenen {} Abstand {}".format(*["ja" if x else "nein" for x in teile])}

    if typ == "rsi2":  # v4: kurzer Ruecksetzer (RSI 2 tief) in einem Wert, der ueber dem 200-Tage-Schnitt steht
        r2, s200 = ind["rsi2"][i], ind["sma200"][i]
        if r2 is None or s200 is None:
            return None
        grenze = float(s.get("rsi_max", 15))
        teile = [c[i] > s200, r2 < grenze]
        sig = all(teile)
        # Rangliste (getestet 2001-2026): tiefer Ruecksetzer UND starker Trend zuerst
        mix = ((10 - r2) / 10 + 5 * (c[i] / s200 - 1)) / 2.5
        return {**basis, "signal": sig, "staerke": _clip(mix) if sig else 0.0,
                "nah": 1.0 if sig else _clip(1 - (r2 - grenze) / 50) * (1.0 if teile[0] else 0.5),
                "info": f"RSI2 {r2:.1f} (unter {grenze:g}: {'ja' if teile[1] else 'nein'}), "
                        f"{c[i] / s200 - 1:+.0%} ueber SMA200 ({'ja' if teile[0] else 'nein'})"}
    raise ValueError(f"unbekannte Strategie {name}")


def punkte(sig, ind, i, tag_ind=None, gewicht=1.0, lern=False, nur_staerke=False):
    """Rangliste: Signal-Staerke 60 %, Trend 20 %, Volumen 20 %. Bei Lern-Trades zaehlt 'nah' statt 'staerke'.
    nur_staerke (v4, Einstellung rang = staerke): nur die Staerke der Strategie zaehlt (so wurde sie getestet)."""
    if nur_staerke:
        return round((sig["nah"] if lern else sig["staerke"]) * gewicht, 4)
    ti = tag_ind if tag_ind is not None else ind
    j = len(ti["c"]) - 1 if tag_ind is not None else i
    s200 = ti["sma200"][j]
    trend = _clip((ti["c"][j] / s200 - 1) * 5) if s200 else 0.5
    va = ind["vavg20"][i]
    vol = _clip(ind["v"][i] / va / 2) if va else 0.5
    st = sig["nah"] if lern else sig["staerke"]
    return round((0.6 * st + 0.2 * trend + 0.2 * vol) * gewicht, 4)


def nachziehen(s):
    return s.get("ausstieg") == "nachziehen"


def regel_ausstieg(s):
    """v4: Ausstieg nach einer Regel auf fertigen Tageskerzen (z. B. Schluss ueber dem 5-Tage-Schnitt),
    verkauft wird zur Eroeffnung danach. Kein festes Ziel."""
    return s.get("ausstieg") == "regel"


def regel_erfuellt(ind, j, s):
    """True, wenn die (fertige) Kerze j die Ausstiegs-Regel erfuellt. Nur Kerzen 0..j -> keine Zukunfts-Daten."""
    regel = s.get("regel") or "schluss_ueber_sma"
    if regel != "schluss_ueber_sma":
        raise ValueError(f"unbekannte Regel {regel}")
    n = int(s.get("regel_sma") or 5)
    reihe = ind.get(f"sma{n}")
    if reihe is None:
        reihe = ind.setdefault("_sma", {}).get(n)
        if reihe is None:
            reihe = ind["_sma"][n] = sma(ind["c"], n)
    return reihe[j] is not None and ind["c"][j] > reihe[j]


def ausstieg_preise(einstieg, a, s):
    """Stop = stop_atr x ATR unter dem Einstieg, Ziel = ziel_r x Stop-Abstand darueber.
    Bei ausstieg = nachziehen oder regel gibt es kein festes Ziel (unendlich)."""
    dist = float(s.get("stop_atr", 1.5)) * a
    if nachziehen(s) or regel_ausstieg(s):
        return einstieg - dist, float("inf")
    return einstieg - dist, einstieg + float(s.get("ziel_r", 2.0)) * dist


def ausstieg_verlauf(ind, j0, einstieg, stop, ziel, zeit_k, s):
    """
    Gleiche Ausstiegs-Regeln fuer Backtest UND Schatten-Trades. Start bei Kerze j0 (= erste Kerze nach dem Signal,
    Einstieg zu ihrer Eroeffnung). Pro Kerze: 1) Stop (zuerst, vorsichtig) 2) Ziel 3) Zeitstop (Schlusskurs).
    Bei nachziehen steigt der Stop NACH jeder fertigen Kerze auf (hoechstes Hoch seit Einstieg - nachzieh_atr x ATR).
    v4 regel: nach jeder fertigen Kerze j (ab der Einstiegs-Kerze) Regel pruefen; erfuellt oder zeit_k Kerzen
    erreicht -> Verkauf zur Eroeffnung der Kerze j+1 (so handelt auch der Bot: erster Lauf nach der Eroeffnung).
    Rueckgabe (ausstieg, grund, j, stop_am_ende) oder None, wenn der Trade am Ende der Daten noch offen ist.
    """
    nach = nachziehen(s)
    regel = regel_ausstieg(s)
    k_atr = float(s.get("nachzieh_atr", 3.0))
    stop_start, hoch = stop, einstieg
    for j in range(j0, len(ind["c"])):
        o, h, l, c = ind["o"][j], ind["h"][j], ind["l"][j], ind["c"][j]
        if l <= stop:
            return min(stop, o), ("Nachzieh-Stop" if stop > stop_start else "Stop"), j, stop
        if h >= ziel:
            return max(ziel, o), "Ziel", j, stop
        if regel:
            erfuellt = regel_erfuellt(ind, j, s)
            if erfuellt or j - j0 + 1 >= zeit_k:
                if j + 1 >= len(ind["c"]):
                    return None  # Verkauf erst zur naechsten Eroeffnung -> noch offen
                return ind["o"][j + 1], ("Regel" if erfuellt else "Zeit"), j + 1, stop
            continue
        if j - j0 + 1 >= zeit_k:
            return c, "Zeit", j, stop
        if nach:
            hoch = max(hoch, h)
            a = ind["atr"][j]
            if a:
                stop = max(stop, hoch - k_atr * a)
    return None


def nachzieh_stop(ind, ein_t, stunden, einstieg, stop_start, s):
    """
    Fuer den LIVE-Bot: wo steht der Nachzieh-Stop jetzt? Nur fertige Kerzen (ind), Stop faellt nie.
    Kauf-Kerze (hat VOR dem Kauf begonnen): nur ihr Schluss zaehlt, denn ihr Hoch kann vor dem Kauf gewesen sein.
    Kerzen, die beim Kauf oder danach beginnen: ihr Hoch zaehlt (wie im Backtest).
    """
    from datetime import timedelta
    k_atr = float(s.get("nachzieh_atr", 3.0))
    stop, hoch = float(stop_start), float(einstieg)
    for i, t in enumerate(ind["t"]):
        if t + timedelta(hours=stunden) <= ein_t:
            continue  # ganz vor dem Kauf
        hoch = max(hoch, ind["c"][i] if t < ein_t else ind["h"][i])
        a = ind["atr"][i]
        if a:
            stop = max(stop, hoch - k_atr * a)
    return stop


def ueber_200(ind):
    """Markt-Filter: letzter fertiger Schluss ueber dem 200-Tage-Schnitt?"""
    s = ind["sma200"][-1] if ind and ind["sma200"] else None
    return None if s is None else ind["c"][-1] > s


def plus_20(ind, i=None):
    """v4 Markt-Filter 2: Schluss hoeher als vor 20 Handelstagen? (Markt steigt auch kurzfristig.)
    Getestet 2001-2026: halbiert den Absturz in schlechten Phasen (2011-18, 2025-26), kostet in guten wenig."""
    if not ind or not ind["c"]:
        return None
    i = len(ind["c"]) - 1 if i is None else i
    return None if i < 20 else ind["c"][i] > ind["c"][i - 20]


def simuliere(kerzen, ind, name, s, erlaubt=None, gebuehr=0.0, ab=None, bis=None, ueberlappend=False):
    """
    Backtest einer Strategie auf einem Wert. Signal bei Schluss von Kerze i -> Einstieg zur Eroeffnung von i+1.
    Stop zuerst, wenn eine Kerze Stop und Ziel beruehrt. Luecke unter den Stop -> Eroeffnungskurs.
    erlaubt(t) -> bool: Markt-Filter zur Zeit t. gebuehr: pro Seite (Anteil vom Preis).
    Rueckgabe: Liste von Trades {ein_t, aus_t, ein, aus, stop, r, kerzen, grund}.
    ueberlappend (v4, fuer die Depot-Simulation): jedes Signal wird ein Trade, auch wenn der Wert noch "offen" ist.
    Das Depot nimmt dann nur, was frei ist (wie der Bot: nimmt das Depot ein Signal nicht, bleibt der Wert frei).
    """
    trades, n, i = [], len(kerzen), 0
    zeit_k = int(s.get("zeit_kerzen", 5))
    while i < n - 1:
        t = ind["t"][i]
        if (ab and t < ab) or (bis and t >= bis):
            i += 1
            continue
        sg = signal(name, ind, i, s)
        if not sg or not sg["signal"] or (erlaubt and not erlaubt(t)):
            i += 1
            continue
        e = ind["o"][i + 1]
        stop, ziel = ausstieg_preise(e, sg["atr"], s)
        risiko = e - stop  # 1R = Abstand zum ERSTEN Stop (auch wenn der Stop spaeter nachzieht)
        v = ausstieg_verlauf(ind, i + 1, e, stop, ziel, zeit_k, s)
        if v is None:
            break  # Trade am Ende der Daten noch offen -> nicht zaehlen
        aus, grund, j, _ = v
        r = ((aus - e) - gebuehr * (e + aus)) / risiko
        # Wann am Tag j verkauft? Regel/Zeit bei regel = Eroeffnung, Luecke durch den Stop = Eroeffnung, sonst spaeter
        wann = "open" if ((regel_ausstieg(s) and grund in ("Regel", "Zeit")) or (j > i + 1 and aus == ind["o"][j])) \
            else "spaeter"
        trades.append({"ein_t": ind["t"][i + 1], "aus_t": ind["t"][j], "ein": e, "aus": aus, "stop": stop,
                       "r": round(r, 4), "kerzen": j - i, "grund": grund, "aus_wann": wann,
                       "staerke": sg.get("staerke", 0.0), "sig_t": ind["t"][i]})
        i = i + 1 if ueberlappend else j  # max. 1 Position pro Wert (ausser fuer die Depot-Simulation)
    return trades
