#!/usr/bin/env python3
"""
v5 Kern-Strategie (nach Mebane Faber, veroeffentlicht 2007, nichts angepasst ausser dem Anteil):
Breite ETFs halten, solange sie am letzten Boersentag des Monats UEBER ihrem 200-Tage-Schnitt schliessen, sonst Bargeld.
Einmal im Monat entscheiden, Handel beim ersten Lauf mit offener Boerse. Kein Stop: der Monats-Filter ist die Bremse.
Warum und Zahlen: FORSCHUNG.md, Abschnitt v5.
"""
import strategien as st

KLEIN = 0.02   # Abweichung unter 2 % vom Konto -> nicht handeln (spart Kosten)


def einstellungen(cfg):
    k = cfg.get("kern") or {}
    return k if k.get("aktiv") else None


def werte(cfg):
    k = einstellungen(cfg)
    return list(k["werte"]) if k else []


def monats_signal(ind, now, n=200):
    """(Monat 'JJJJ-MM', ueber n-Tage-Schnitt?) am letzten fertigen Handelstag des VORMONATS. None = zu wenig Daten."""
    vor = (now.year, now.month - 1) if now.month > 1 else (now.year - 1, 12)
    tage = [i for i, t in enumerate(ind["t"]) if (t.year, t.month) == vor] if ind else []
    if not tage:
        return None
    i = tage[-1]
    schnitt = st.sma(ind["c"][:i + 1], n)[-1]
    if schnitt is None:
        return None
    return f"{vor[0]}-{vor[1]:02d}", ind["c"][i] > schnitt


def plan(cfg, inds, now):
    """Ziel-Anteile fuer diesen Monat {sym: Anteil}. None, wenn ein Wert keine Daten hat (dann gar nichts tun)."""
    k = einstellungen(cfg)
    ziel, monat = {}, None
    for sym in k["werte"]:
        sig = monats_signal(inds.get((sym, "tag")), now, int(k.get("schnitt_tage", 200)))
        if sig is None:
            return None, None
        monat = sig[0]
        ziel[sym] = float(k["anteil"]) if sig[1] else 0.0
    return monat, ziel


def lauf(z, cfg, now, inds, alp_pos, equity, cash, boerse_ok, kauf_sperre, order, fill, protokoll, offen=()):
    """Einmal pro Monat umstellen. Klappt eine Order nicht, probiert es der naechste Lauf wieder (nur der Rest)."""
    if not einstellungen(cfg):
        return
    merk = z.setdefault("kern", {})
    monat, ziel = plan(cfg, inds, now)
    if monat is None:
        fehlt = [s for s in werte(cfg) if monats_signal(inds.get((s, "tag")), now) is None]
        merk["problem"] = f"zu wenig Kurse fuer {', '.join(fehlt)}, seit {now:%d.%m. %H:%M} UTC"
        protokoll(now, "FEHLER", f"KERN: zu wenig Kurse fuer {', '.join(fehlt)} -> diesmal nichts tun")
        return
    merk.pop("problem", None)
    if merk.get("monat") == monat and merk.get("fertig"):
        return
    if not boerse_ok:
        return
    ist = {s: abs(float(alp_pos[s]["market_value"])) if s in alp_pos else 0.0 for s in ziel}
    merk.update(monat=monat, ziel=ziel, fertig=False)
    alles_ok = True
    # zuerst verkaufen, dann kaufen (Bargeld)
    for sym in sorted(ziel, key=lambda s: ziel[s] * equity - ist[s]):
        diff = ziel[sym] * equity - ist[sym]
        raus = ziel[sym] == 0 and ist[sym] > 0
        if abs(diff) < KLEIN * equity and not raus:
            continue
        if sym in offen:  # alte Order haengt noch (auch teilweise ausgefuehrt) -> nie doppelt kaufen
            protokoll(now, "KERN", f"{sym}: Order laeuft noch -> warten")
            alles_ok = False
            continue
        try:
            if diff < 0:
                if raus:
                    body = {"symbol": sym, "qty": alp_pos[sym]["qty"], "side": "sell"}
                else:
                    body = {"symbol": sym, "notional": f"{-diff:.2f}", "side": "sell"}
            else:
                if kauf_sperre:
                    protokoll(now, "KERN", f"{sym}: Kauf gesperrt ({kauf_sperre})")
                    alles_ok = False
                    continue
                usd = min(diff, cash * 0.95)
                if usd < KLEIN * equity:
                    protokoll(now, "KERN", f"{sym}: zu wenig Bargeld -> naechster Lauf")
                    alles_ok = False
                    continue
                body = {"symbol": sym, "notional": f"{usd:.2f}", "side": "buy"}
            o = fill(order({**body, "type": "market", "time_in_force": "day"})["id"])
            if not o or o.get("status") != "filled":
                protokoll(now, "KERN", f"{sym}: Order noch nicht ausgefuehrt -> naechster Lauf prueft")
                alles_ok = False
                continue
            wert = float(o["filled_qty"]) * float(o["filled_avg_price"])
            cash += wert if diff < 0 else -wert
            protokoll(now, "KERN", f"{sym}: {'verkauft' if diff < 0 else 'gekauft'} {wert:.2f} $ zu "
                                   f"{float(o['filled_avg_price']):.2f} (Monat {monat}, Ziel {ziel[sym]:.0%})")
        except Exception as e:
            protokoll(now, "FEHLER", f"KERN {sym}: {str(e)[:120]}")
            alles_ok = False
    merk["fertig"] = alles_ok


def bericht_zeilen(z, alp_pos, equity):
    m = z.get("kern")
    if m and m.get("problem"):
        return ["", f"## ⚠️ Kern-Depot steht: {m['problem']}"]
    if not m or not m.get("ziel"):
        return []
    out = ["", f"## Kern-Depot (v5, Signal vom Monatsende {m['monat']})", "",
           "| ETF | Regel sagt | Wert jetzt | Plus/Minus |", "|---|---|---|---|"]
    for s, a in m["ziel"].items():
        p = alp_pos.get(s)
        out.append(f"| {s} | {'halten' if a else 'Bargeld'} | {float(p['market_value']):.2f} $ | "
                   f"{float(p.get('unrealized_pl') or 0):+.2f} $ |" if p else f"| {s} | {'halten' if a else 'Bargeld'} | – | – |")
    return out
