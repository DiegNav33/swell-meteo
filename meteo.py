"""Lit les prévisions de la NOAA (GFS et GFS-Wave) et écrit un petit fichier pour quelques spots de surf.

Seuls les champs utiles sont téléchargés, grâce aux index de la NOAA. En cas de problème, rien n'est écrit : l'ancien fichier reste.
"""
import concurrent.futures as cf
import datetime as dt
import json
import math
import sys
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

import eccodes as ec
import numpy as np

from spots import SPOTS
from surf import bearing, breaking, cover, distance, onshore, whole

BASE = "https://noaa-gfs-bdp-pds.s3.amazonaws.com"
STEP, LAST = 3, 120
WAVE = {(n, f"{i} in sequence"): f"{n}{i}" for n in ("SWELL", "SWPER", "SWDIR") for i in (1, 2, 3)}
WAVE.update({("WVHGT", "surface"): "SWELL0", ("WVPER", "surface"): "SWPER0", ("WVDIR", "surface"): "SWDIR0", ("HTSGW", "surface"): "HTSGW"})
AIR = {("UGRD", "10 m above ground"): "U", ("VGRD", "10 m above ground"): "V", ("PRATE", "surface"): "RAIN",
       ("LCDC", "low cloud layer"): "LOW", ("MCDC", "middle cloud layer"): "MID", ("HCDC", "high cloud layer"): "HIGH"}


def get(url, span=None):
    head = {"User-Agent": "Mozilla/5.0"}
    if span:
        head["Range"] = f"bytes={span[0]}-{span[1]}"
    for turn in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                raise
        except (OSError, TimeoutError):
            pass
        time.sleep(2 * 2 ** turn)
    raise RuntimeError("pas de réponse : " + url)


def urls(run, f):
    d, h = run.strftime("%Y%m%d"), run.strftime("%H")
    return (f"{BASE}/gfs.{d}/{h}/wave/gridded/gfswave.t{h}z.global.0p25.f{f:03d}.grib2", f"{BASE}/gfs.{d}/{h}/atmos/gfs.t{h}z.pgrb2.0p25.f{f:03d}")


def latest(now):
    """La dernière prévision entièrement en ligne."""
    run = now.replace(hour=now.hour // 6 * 6, minute=0, second=0, microsecond=0)
    for _ in range(8):
        try:
            for u in urls(run, LAST):
                get(u + ".idx")
            return run
        except urllib.error.HTTPError:
            run -= dt.timedelta(hours=6)
    raise RuntimeError("aucune prévision récente")


def fields(url, wanted):
    """Les champs voulus d'un fichier, en grilles de 0,25° (du pôle nord au pôle sud, puis vers l'est)."""
    rows = [l.split(":") for l in get(url + ".idx").decode().splitlines() if l]
    out, spans = {}, []
    for i, r in enumerate(rows):
        key = wanted.get((r[3], r[4]))
        # « 0-3 hour ave » est une moyenne : on veut l'instant
        if key is None or key in out or "ave" in r[5] or "acc" in r[5]:
            continue
        out[key] = None
        end = int(rows[i + 1][1]) - 1 if i + 1 < len(rows) else int(r[1]) + (4 << 20)
        spans.append((key, int(r[1]), end))
    if len(out) != len(set(wanted.values())):
        raise RuntimeError("champs manquants dans " + url)
    for key, a, b in spans:
        g = ec.codes_new_from_message(get(url, (a, b)))
        try:
            if (ec.codes_get(g, "Ni"), ec.codes_get(g, "Nj")) != (1440, 721) or ec.codes_get(g, "latitudeOfFirstGridPointInDegrees") != 90 or ec.codes_get(g, "longitudeOfFirstGridPointInDegrees") != 0:
                raise RuntimeError("grille inattendue")
            ec.codes_set(g, "missingValue", 1e20)
            v = ec.codes_get_values(g).astype("f4")
        finally:
            ec.codes_release(g)
        v[v > 1e19] = np.nan
        out[key] = v.reshape(721, 1440)
    return out


def sea_cell(seas, lat, lon, sea):
    """La case de mer la plus proche, de préférence vers le large."""
    j0, i0, best = round((90 - lat) * 4), round((lon % 360) * 4), None
    for j in range(j0 - 4, j0 + 5):
        for i in range(i0 - 5, i0 + 6):
            if not math.isfinite(seas[j, i % 1440]):
                continue
            a, o = 90 - j / 4, i / 4
            off = abs((bearing(lat, lon, a, o) - sea + 180) % 360 - 180)
            km = distance(lat, lon, a, o) * (1 + off / 60)
            if best is None or km < best[0]:
                best = (km, j, i % 1440)
    if best is None:
        raise RuntimeError(f"pas de mer près de {lat}, {lon}")
    return best[1:]


def main(path, last=LAST):
    now = dt.datetime.now(dt.timezone.utc)
    run = latest(now)
    steps = list(range(0, last + 1, STEP))

    cells = {}

    def one(f):
        w, a = urls(run, f)
        w, a = fields(w, WAVE), fields(a, AIR)
        got = {}
        for name, (lat, lon, sea, lo, hi, gain, _) in SPOTS.items():
            j, i = sea_cell(w["HTSGW"], lat, lon, sea)
            if f == 0:
                cells[name] = (90 - j / 4, (i / 4 + 180) % 360 - 180, float(w["HTSGW"][j, i]))
            trains = [tuple(float(w[n + str(k)][j, i]) for n in ("SWELL", "SWPER", "SWDIR")) for k in range(4)]
            h, t, way = breaking(whole(trains, float(w["HTSGW"][j, i])), lo, hi, gain)
            y, x = round((90 - lat) * 4), round((lon % 360) * 4) % 1440
            u, v = float(a["U"][y, x]), float(a["V"][y, x])
            speed, frm = math.hypot(u, v) * 3.6, math.degrees(math.atan2(-u, -v)) % 360
            row = (round(h, 1), round(t, 1), round(sea if way is None else way), round(speed), round(frm), round(onshore(speed, frm, sea)),
                   round(cover(*(float(a[k][y, x]) for k in ("LOW", "MID", "HIGH")))), round(max(0.0, float(a["RAIN"][y, x])) * 3600, 1))
            if not all(map(math.isfinite, row)):
                raise RuntimeError("valeur invalide : " + name)
            got[name] = row
        return got

    with cf.ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(one, steps))
    out = {"version": 1, "source": "NOAA / NWS / NCEP, GFS et GFS-Wave", "run": run.strftime("%Y-%m-%dT%H:%MZ"), "start": int(run.timestamp()), "step": STEP * 3600, "spots": []}
    names = ("height", "period", "swell", "wind", "from", "onshore", "clouds", "rain")
    for name, s in SPOTS.items():
        d = {"id": name, "tz": int(now.astimezone(ZoneInfo(s[6])).utcoffset().total_seconds() // 60)}
        for k, n in enumerate(names):
            d[n] = [r[name][k] for r in rows]
        out["spots"].append(d)
    with open(path, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    for name, s in SPOTS.items():
        c, r = cells[name], rows[0][name]
        print(f"{name:16} case {c[0]:7.2f} {c[1]:8.2f} ({distance(s[0], s[1], c[0], c[1]):3.0f} km)  large {c[2]:4.1f} m  vague {r[0]:4.1f} m {r[1]:4.1f} s de {r[2]:3}°  vent {r[3]:2} km/h de {r[4]:3}° ({r[5]:+3})  ciel {r[6]:3} %  pluie {r[7]}")
    print(out["run"], len(steps), "échéances")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "meteo.json", int(sys.argv[2]) if len(sys.argv) > 2 else LAST)
