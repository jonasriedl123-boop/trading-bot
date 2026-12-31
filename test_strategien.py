#!/usr/bin/env python3
"""
Tests mit Fake-Kursen (BOT-PLAN Teil B 10.4): rechnet der Code richtig und nutzt er KEINE Zukunfts-Daten?
  python3 test_strategien.py
"""
import json
import math
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

import strategien as st

CFG = json.loads((Path(__file__).resolve().parent / "config.json").read_text(encoding="utf-8"))


def fake_kerzen(n, seed=1, start=100.0, drift=0.0005, vola=0.02):
    rnd = random.Random(seed)
    t0 = datetime(2022, 1, 1, tzinfo=timezone.utc)
    out, c = [], start
    for i in range(n):
        o = c
        c = max(1.0, o * math.exp(rnd.gauss(drift, vola)))
        h = max(o, c) * (1 + abs(rnd.gauss(0, vola / 2)))
        l = min(o, c) * (1 - abs(rnd.gauss(0, vola / 2)))
        out.append({"t": t0 + timedelta(hours=4 * i), "o": o, "h": h, "l": l, "c": c, "v": rnd.uniform(100, 1000)})
    return out


def test_indikatoren():
    x = [1, 2, 3, 4, 5, 6]
    assert st.sma(x, 3)[2:] == [2, 3, 4, 5]
    assert st.roll(x, 3)[2:] == [3, 4, 5, 6]
    assert st.roll([5, 4, 3, 2, 1, 0], 3, groesstes=False)[2:] == [3, 2, 1, 0]
    assert st.rsi([float(i) for i in range(30)])[-1] == 100.0
    k = fake_kerzen(50)
    a = st.atr([b["h"] for b in k], [b["l"] for b in k], [b["c"] for b in k])
    assert a[13] is None and a[14] > 0


def test_keine_zukunftsdaten():
    """Signal an Stelle i muss gleich sein, egal ob die Kerzen danach existieren oder komplett anders sind."""
    k = fake_kerzen(700, seed=7)
    voll = st.vorberechnen(k)
    for name, s in CFG["strategien"].items():
        for i in range(260, 700, 37):
            kurz_ind = st.vorberechnen(k[:i + 1])
            anders = k[:i + 1] + fake_kerzen(50, seed=99, start=k[i]["c"] * 3)  # verrueckte Zukunft
            anders_ind = st.vorberechnen(anders)
            a, b, c = (st.signal(name, voll, i, s), st.signal(name, kurz_ind, i, s), st.signal(name, anders_ind, i, s))
            assert a == b == c, (name, i, a, b)


def test_breakout_erkennt_ausbruch():
    k = [{"t": datetime(2020, 1, 1, tzinfo=timezone.utc) + timedelta(days=i), "o": 100, "h": 101, "l": 99,
          "c": 100 + (i % 3) * 0.1, "v": 1} for i in range(260)]
    k[-1] = dict(k[-1], o=100, h=110, c=109)  # klarer Ausbruch
    ind = st.vorberechnen(k)
    sg = st.signal("breakout_tag", ind, len(k) - 1, CFG["strategien"]["breakout_tag"])
    assert sg["signal"], sg
    sg4 = st.signal("breakout_4h", ind, len(k) - 1, CFG["strategien"]["breakout_4h"])
    assert sg4["signal"] and sg4["staerke"] == 1.0
    sg_vor = st.signal("breakout_tag", ind, len(k) - 2, CFG["strategien"]["breakout_tag"])
    assert not sg_vor["signal"]


def test_simulation_rechnet_richtig():
    """Fake-Trade: Einstieg 100, ATR bekannt -> Ziel muss genau +ziel_r R bringen (ohne Gebuehr)."""
    t0 = datetime(2020, 1, 1, tzinfo=timezone.utc)
    k = [{"t": t0 + timedelta(days=i), "o": 100, "h": 101, "l": 99, "c": 100, "v": 1} for i in range(260)]
    k.append({"t": t0 + timedelta(days=260), "o": 100, "h": 106, "l": 99.5, "c": 105, "v": 1})  # Ausbruch
    k.append({"t": t0 + timedelta(days=261), "o": 105, "h": 105.5, "l": 104.8, "c": 105.2, "v": 1})  # Einstieg 105
    k.append({"t": t0 + timedelta(days=262), "o": 105.2, "h": 200, "l": 105, "c": 150, "v": 1})  # Ziel sicher
    ind = st.vorberechnen(k)
    s = CFG["strategien"]["breakout_tag"]
    tr = st.simuliere(k, ind, "breakout_tag", s)
    assert len(tr) == 1 and tr[0]["grund"] == "Ziel" and tr[0]["ein"] == 105, tr
    assert abs(tr[0]["r"] - s["ziel_r"]) < 1e-9, tr
    tr_g = st.simuliere(k, ind, "breakout_tag", s, gebuehr=0.0025)
    assert tr_g[0]["r"] < tr[0]["r"]
    # Stop: Kerze faellt durch den Stop -> genau -1R (ohne Luecke)
    k2 = k[:-1] + [{"t": t0 + timedelta(days=262), "o": 105.2, "h": 105.3, "l": 50, "c": 60, "v": 1}]
    tr2 = st.simuliere(k2, st.vorberechnen(k2), "breakout_tag", s)
    assert tr2[0]["grund"] == "Stop" and abs(tr2[0]["r"] + 1) < 1e-9, tr2
    # Luecke unter den Stop -> Eroeffnungskurs (schlechter als -1R)
    k3 = k[:-1] + [{"t": t0 + timedelta(days=262), "o": 80, "h": 81, "l": 79, "c": 80, "v": 1}]
    tr3 = st.simuliere(k3, st.vorberechnen(k3), "breakout_tag", s)
    assert tr3[0]["aus"] == 80 and tr3[0]["r"] < -1


def test_zufall_hat_keinen_vorteil():
    """Auf reinem Zufall (ohne Trend) darf keine Strategie systematisch viel gewinnen -> Code schummelt nicht."""
    for name, s in CFG["strategien"].items():
        summe, n = 0.0, 0
        for seed in range(6):
            k = fake_kerzen(1500, seed=seed, drift=0.0)
            tr = st.simuliere(k, st.vorberechnen(k), name, s)
            summe += sum(t["r"] for t in tr)
            n += len(tr)
        assert n > 0, name
        assert summe / n < 0.35, (name, summe / n, n)


def test_trend_erkennt_konstanten_anstieg():
    """Gleichmaessig steigender Kurs -> Signal. Fallend oder wild hin und her -> kein Signal."""
    import math as m
    t0 = datetime(2020, 1, 1, tzinfo=timezone.utc)
    def reihe(f):
        out = []
        for i in range(300):
            c = f(i)
            out.append({"t": t0 + timedelta(days=i), "o": c * 0.998, "h": c * 1.01, "l": c * 0.99, "c": c, "v": 1})
        return out
    s = CFG["strategien"]["trend_tag"]
    for name, f, soll in (("steigt", lambda i: 100 * m.exp(0.002 * i) * (1 + 0.003 * m.sin(i)), True),
                          ("faellt", lambda i: 100 * m.exp(-0.002 * i), False),
                          ("zackig", lambda i: 100 + 25 * m.sin(i / 6), False)):
        k = reihe(f)
        sg = st.signal("trend_tag", st.vorberechnen(k), len(k) - 1, s)
        assert sg["signal"] == soll, (name, sg)


def test_nachzieh_stop_laesst_gewinne_laufen():
    """Kurs steigt stark und faellt dann: fester Ausstieg nimmt +2R, Nachzieh-Stop reitet den Trend weiter."""
    t0 = datetime(2020, 1, 1, tzinfo=timezone.utc)
    k = [{"t": t0 + timedelta(days=i), "o": 100, "h": 101, "l": 99, "c": 100, "v": 1} for i in range(260)]
    k.append({"t": t0 + timedelta(days=260), "o": 100, "h": 106, "l": 99.5, "c": 105, "v": 1})  # Ausbruch
    c = 105.0
    for d in range(30):  # 30 Tage gleichmaessig rauf (+1,5 %/Tag), kleine Kerzen
        o, c = c, c * 1.015
        k.append({"t": t0 + timedelta(days=261 + d), "o": o, "h": c * 1.003, "l": o * 0.997, "c": c, "v": 1})
    for d in range(10):  # dann Absturz
        o, c = c, c * 0.95
        k.append({"t": t0 + timedelta(days=291 + d), "o": o, "h": o, "l": c, "c": c, "v": 1})
    ind = st.vorberechnen(k)
    fest = st.simuliere(k, ind, "breakout_tag", CFG["strategien"]["breakout_tag"])
    lauf = st.simuliere(k, ind, "breakout_tag_lauf", CFG["strategien"]["breakout_tag_lauf"])
    assert fest and lauf, (fest, lauf)
    assert lauf[0]["grund"] == "Nachzieh-Stop" and lauf[0]["r"] > 3, lauf[0]
    assert lauf[0]["r"] > fest[0]["r"], (fest[0], lauf[0])
    assert lauf[0]["stop"] < lauf[0]["ein"]  # 1R bleibt der ERSTE Stop


def test_live_nachzieh_stop_wie_backtest():
    """Der Live-Bot (nachzieh_stop) muss den Stop genau gleich rechnen wie der Backtest (ausstieg_verlauf)."""
    k = fake_kerzen(400, seed=3, drift=0.004, vola=0.01)
    s = {"ausstieg": "nachziehen", "nachzieh_atr": 2.5}
    ind = st.vorberechnen(k)
    j0, e = 300, k[300]["o"]
    stop0 = e - 3 * ind["atr"][299]
    natuerlich = st.ausstieg_verlauf(ind, j0, e, stop0, float("inf"), 999, s)
    ende = natuerlich[2] if natuerlich else len(k) - 2
    ms = sorted({j0, j0 + 3, (j0 + ende) // 2, ende - 2})
    assert ende - j0 >= 8, ende  # Testdaten muessen eine Weile im Trade bleiben
    for m in [x for x in ms if j0 <= x < ende - 1]:
        k2 = [dict(x) for x in k[:m + 2]]
        k2[m + 1] = dict(k2[m + 1], l=0.01, o=k2[m + 1]["o"])  # Kerze m+1 crasht -> Ausstieg am aktuellen Stop
        ind2 = st.vorberechnen(k2)
        v = st.ausstieg_verlauf(ind2, j0, e, stop0, float("inf"), 999, s)
        assert v and v[2] == m + 1, (m, v)
        live = st.nachzieh_stop(st.vorberechnen(k[:m + 1]), k[j0]["t"], 4, e, stop0, s)
        assert abs(live - v[3]) < 1e-9, (m, live, v[3])
    # Kauf MITTEN in einer Kerze: deren Hoch zaehlt nicht (kann vor dem Kauf gewesen sein), nur ihr Schluss
    mitte = k[j0]["t"] + timedelta(hours=2)
    a = st.nachzieh_stop(st.vorberechnen(k[:j0 + 1]), mitte, 4, e, stop0, s)
    b = st.nachzieh_stop(st.vorberechnen(k[:j0 + 1]), k[j0]["t"], 4, e, stop0, s)
    assert a <= b


def test_noten_bevorzugen_gute_strategien():
    import noten as nt
    bt = {"gut": {"versteckt": {"n": 300, "schnitt_r": 0.10}}, "schlecht": {"versteckt": {"n": 300, "schnitt_r": -0.2}},
          "wenig": {"versteckt": {"n": 5, "schnitt_r": 0.9}}}
    # alte Lern-Trades ohne volles Signal + Schatten gegen den Filter zaehlen NICHT
    trades = [{"strategie": "gut", "symbol": "A", "r": "-1.2", "info": "Trend ja Ruecklauf ja RSI nein"},
              {"strategie": "START", "symbol": "BTC/USD", "r": "-0.4", "info": "Test"},
              {"strategie": "gut", "symbol": "A", "r": "2.0", "signal": "ja", "filter": "ja"},
              {"strategie": "gut", "symbol": "A", "r": "-1.0", "info": "Schluss 10 vs 55-Tage-Hoch 9", "trend": "AB"}]
    schatten = [{"strategie": "schlecht", "symbol": "B", "r": "-1", "status": "Stop", "filter": ""},
                {"strategie": "schlecht", "symbol": "B", "r": "1.5", "status": "Ziel", "filter": "ja"},
                {"strategie": "neu", "symbol": "C", "r": "", "status": "offen", "filter": "ja"}]
    n = nt.berechnen(trades, schatten, bt, ["gut", "schlecht", "wenig", "neu"])
    g, s, w, neu = (n["strategien"][x] for x in ("gut", "schlecht", "wenig", "neu"))
    assert g["live_n"] == 1 and abs(g["erwartung_r"] - (30 * 0.10 + 2.0) / 31) < 1e-3, g
    assert s["live_n"] == 1 and not s["ok"] and s["gewicht"] < 1, s
    assert w["backtest_r"] == 0 and w["ok"], w  # Backtest mit nur 5 Trades = kein Vorwissen
    assert neu["erwartung_r"] == 0 and neu["gewicht"] == 1 and neu["ok"], neu
    assert g["gewicht"] > neu["gewicht"] > s["gewicht"]
    assert 0.85 <= nt.gewicht(n, "gut", "A") / g["gewicht"] <= 1.15
    # Urteile
    assert nt.urteil(trades[0]).startswith("Fehler: kein volles Signal")
    assert nt.urteil({"strategie": "x", "r": "1.2", "grund": "Nachzieh-Stop", "signal": "ja", "filter": "ja"}).startswith("Können")
    assert nt.urteil({"strategie": "x", "r": "-1", "grund": "Stop", "mfe_r": "1.3", "signal": "ja",
                      "filter": "ja"}).startswith("Pech: war schon")


def _tag_reihe(schluesse, t0=datetime(2020, 1, 1, tzinfo=timezone.utc)):
    out = []
    for i, c in enumerate(schluesse):
        o = schluesse[i - 1] if i else c
        out.append({"t": t0 + timedelta(days=i), "o": o, "h": max(o, c) * 1.003, "l": min(o, c) * 0.997, "c": c, "v": 1})
    return out


def test_rsi2_signal():
    """v4 rsi2_tag: Kauf nur bei Ruecksetzer (RSI2 unter rsi_max) UND Schluss ueber dem 200-Tage-Schnitt."""
    s = CFG["strategien"]["rsi2_tag"]
    auf = [100 * 1.002 ** i for i in range(260)]
    k = _tag_reihe(auf + [auf[-1] * 0.98, auf[-1] * 0.96])  # Aufwaertstrend, 2 Tage runter
    sg = st.signal("rsi2_tag", st.vorberechnen(k), len(k) - 1, s)
    assert sg["signal"], sg
    assert 0 < sg["staerke"] <= 1 and "RSI2" in sg["info"], sg
    k2 = _tag_reihe(auf + [auf[-1] * 1.01, auf[-1] * 1.02])  # kein Ruecksetzer
    assert not st.signal("rsi2_tag", st.vorberechnen(k2), len(k2) - 1, s)["signal"]
    ab = [100 * 0.998 ** i for i in range(260)]
    k3 = _tag_reihe(ab + [ab[-1] * 0.98, ab[-1] * 0.96])  # Ruecksetzer, aber Abwaertstrend (unter SMA200)
    assert not st.signal("rsi2_tag", st.vorberechnen(k3), len(k3) - 1, s)["signal"]
    # Rangliste: tieferer Ruecksetzer + staerkerer Trend = mehr Staerke
    k4 = _tag_reihe([100 * 1.004 ** i for i in range(260)] + [100 * 1.004 ** 259 * 0.97, 100 * 1.004 ** 259 * 0.93])
    assert st.signal("rsi2_tag", st.vorberechnen(k4), len(k4) - 1, s)["staerke"] > sg["staerke"]
    assert st.punkte(sg, None, 0, nur_staerke=True, gewicht=2.0) == round(sg["staerke"] * 2, 4)


def test_regel_ausstieg_backtest():
    """v4: Regel 'Schluss ueber 5-Tage-Schnitt' -> Verkauf zur Eroeffnung DANACH. Stop wird vorher geprueft,
    Zeitstop nach zeit_kerzen Kerzen (ab der Kauf-Kerze), kein Blick in die Zukunft."""
    s = {"ausstieg": "regel", "regel": "schluss_ueber_sma", "regel_sma": 5, "stop_atr": 3.0}
    auf = [100 * 1.002 ** i for i in range(260)]
    basis = auf + [auf[-1] * 0.97, auf[-1] * 0.95]  # Signal am Ende
    k = _tag_reihe(basis + [auf[-1] * 0.955, auf[-1] * 1.0, auf[-1] * 1.01, auf[-1] * 1.02])
    ind = st.vorberechnen(k)
    j0 = len(basis)  # Kauf-Kerze (Eroeffnung)
    assert st.ausstieg_preise(100, 2, s) == (94.0, float("inf"))
    v = st.ausstieg_verlauf(ind, j0, k[j0]["o"], k[j0]["o"] - 10, float("inf"), 10, s)
    regel_kerze = next(j for j in range(j0, len(k)) if st.regel_erfuellt(ind, j, s))
    assert v[1] == "Regel" and v[2] == regel_kerze + 1 and v[0] == k[regel_kerze + 1]["o"], (v, regel_kerze)
    # Stop zuerst: Kerze faellt durch den Stop, bevor die Regel greift
    k2 = [dict(x) for x in k]
    k2[j0] = dict(k2[j0], l=k2[j0]["o"] * 0.5)
    v2 = st.ausstieg_verlauf(st.vorberechnen(k2), j0, k[j0]["o"], k[j0]["o"] * 0.9, float("inf"), 10, s)
    assert v2[1] == "Stop" and v2[2] == j0, v2
    # Zeitstop: Kurs faellt langsam weiter (nie ueber dem 5-Tage-Schnitt) -> nach 3 Kerzen raus zur Eroeffnung
    k3 = _tag_reihe(basis + [auf[-1] * 0.95 * 0.997 ** (i + 1) for i in range(6)])
    v3 = st.ausstieg_verlauf(st.vorberechnen(k3), j0, k3[j0]["o"], k3[j0]["o"] * 0.5, float("inf"), 3, s)
    assert v3[1] == "Zeit" and v3[2] == j0 + 3, v3
    # Regel an der letzten Kerze -> Verkauf erst morgen -> "noch offen"
    k4 = _tag_reihe(basis + [auf[-1] * 1.05])
    assert st.ausstieg_verlauf(st.vorberechnen(k4), j0, k4[j0]["o"], k4[j0]["o"] * 0.5, float("inf"), 10, s) is None


def test_simuliere_ueberlappend_und_markt_20():
    """v4: ueberlappend = jedes Signal ein Trade (fuers Depot); normal max. 1 Trade pro Wert gleichzeitig."""
    k = fake_kerzen(1500, seed=11, drift=0.0008, vola=0.02)
    ind = st.vorberechnen(k)
    s = CFG["strategien"]["rsi2_tag"]
    a = st.simuliere(k, ind, "rsi2_tag", s)
    b = st.simuliere(k, ind, "rsi2_tag", s, ueberlappend=True)
    assert a and len(b) >= len(a) and a[0] == b[0]
    assert all(t["aus_wann"] in ("open", "spaeter") and 0 <= t["staerke"] <= 1 for t in b)
    for x, y in zip(a, a[1:]):
        assert y["ein_t"] > x["aus_t"] or (y["ein_t"] >= x["aus_t"] and x["aus_wann"] == "open")
    kk = _tag_reihe([100 + i for i in range(30)])
    assert st.plus_20(st.vorberechnen(kk)) is True
    assert st.plus_20(st.vorberechnen(_tag_reihe([130 - i for i in range(30)]))) is False
    assert st.plus_20(st.vorberechnen(_tag_reihe([100] * 10))) is None


def test_depot_und_zwillinge():
    """v4 backtest.depot: nie mehr als max. Positionen, nie mehr Geld als da ist, 1 Position pro Wert.
    Zwillinge sind genau so lange im Markt wie die echten Trades (fair)."""
    import backtest as bt
    t0 = datetime(2021, 1, 4, tzinfo=timezone.utc)
    serien = {}
    for n in range(10):
        serien[f"W{n}"] = [{"t": t0 + timedelta(days=i), "o": 100.0, "h": 101.0, "l": 99.0, "c": 100.0, "v": 1}
                           for i in range(400)]
    trades = []
    for n in range(10):
        for d in range(1, 300, 7):
            trades.append({"symbol": f"W{n}", "ein_t": t0 + timedelta(days=d), "aus_t": t0 + timedelta(days=d + 3),
                           "ein": 100.0, "aus": 101.0, "stop": 94.0, "r": 1 / 6, "kerzen": 4, "grund": "Regel",
                           "aus_wann": "open", "staerke": n / 10, "sig_t": t0 + timedelta(days=d - 1)})
    d = bt.depot(trades, serien, "aktien")
    assert d["n"] > 0 and d["ertrag"] > 0 and d["absturz"] < 0.001, d  # nur die Gebuehr beim Kauf
    # pro Tag max. 6 neue (10 Signale gleichzeitig) -> genau 6 genommen, die staerksten zuerst
    erster_tag = [t for t in trades if t["ein_t"] == t0 + timedelta(days=1)]
    assert len(erster_tag) == 10
    d1 = bt.depot(erster_tag, serien, "aktien")
    assert d1["n"] == 6, d1
    # Zwillinge (fair): gleicher Signal-Tag, gleich lange im Markt. Flacher Kurs -> genau 0 % minus Gebuehr
    zw = bt.zwillinge(trades[:20], serien, "aktien", anzahl=2)
    assert len(zw) == 2 and all(abs(x - (-20 * 2 * bt.GEBUEHR["aktien"])) < 1e-9 for x in zw), zw
    # Zwilling bleibt GENAU so lange drin: Kurs steigt jeden Tag um 1 -> Zwilling gewinnt dauer Tage (nicht mehr)
    steigend = {"S": [{"t": t0 + timedelta(days=i), "o": 100.0 + i, "h": 101.0 + i, "l": 99.0 + i, "c": 100.0 + i,
                       "v": 1} for i in range(50)]}
    tr = [{"symbol": "S", "ein_t": t0 + timedelta(days=11), "aus_t": t0 + timedelta(days=14), "kerzen": 4,
           "aus_wann": "open", "sig_t": t0 + timedelta(days=10)}]
    zw2 = bt.zwillinge(tr, steigend, "aktien", anzahl=1)
    assert abs(zw2[0] - ((114 - 111) / 111 - 2 * bt.GEBUEHR["aktien"])) < 1e-9, zw2
    # trend=True: nur Werte ueber dem 200-Tage-Schnitt am Signal-Tag (hier: keiner) -> kein Zwilling
    assert bt.zwillinge(tr, steigend, "aktien", anzahl=1, inds={"S": st.vorberechnen(steigend["S"])},
                        trend=True) == [0.0]
    # HART-Pause: 3 Verluste in Folge beim Verkauf zur Eroeffnung -> an dem Tag keine Kaeufe
    tag = t0 + timedelta(days=20)
    verluste = [{"symbol": f"V{n}", "ein_t": t0 + timedelta(days=10 + n), "aus_t": tag, "ein": 100.0, "aus": 95.0,
                 "stop": 94.0, "r": -5 / 6, "kerzen": 5, "grund": "Regel", "aus_wann": "open", "staerke": 0.5}
                for n in range(3)]
    neu = {"symbol": "N", "ein_t": tag, "aus_t": tag + timedelta(days=2), "ein": 100.0, "aus": 101.0, "stop": 94.0,
           "r": 1 / 6, "kerzen": 3, "grund": "Regel", "aus_wann": "open", "staerke": 0.9}
    ser = dict({f"V{n}": serien["W0"] for n in range(3)}, N=serien["W0"])
    d3 = bt.depot(verluste + [neu], ser, "aktien")
    assert d3["n"] == 3 and d3["pause_tage"] == 1, d3  # "N" wurde wegen der Pause nicht gekauft
    gewinn = [dict(verluste[0], aus=110.0)] + verluste[1:]
    d4 = bt.depot(gewinn + [neu], ser, "aktien")
    assert d4["n"] == 4 and d4["pause_tage"] == 0, d4


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok  {name}")
    print("Alle Tests bestanden.")
