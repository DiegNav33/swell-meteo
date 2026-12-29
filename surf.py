"""De la houle du large à la vague du spot. Sans réseau, pour pouvoir le tester."""
import math

G = 9.81
FACE = 0.88


def away(d, lo, hi):
    """Écart en degrés entre une direction et le secteur ouvert, 0 dedans."""
    if (d - lo) % 360 <= (hi - lo) % 360:
        return 0.0
    return min((lo - d) % 360, (d - hi) % 360)


def reach(d, lo, hi):
    """Part de la houle qui arrive : 1 dans le secteur ouvert, puis de moins en moins."""
    return math.exp(-0.5 * (away(d, lo, hi) / 28.0) ** 2)


def breaking(trains, lo, hi, gain):
    """Vague qui casse, à partir des trains de houle (hauteur, période, direction).

    Chaque train compte pour H²T (son énergie qui avance). Hauteur au déferlement : Komar et Gaughan, 0,39 g^1/5 (T H²)^2/5.
    Un fond qui concentre la houle n'agit vraiment que sur les longues périodes.
    FACE est réglé sur les hauteurs annoncées par le service météo américain à Oahu.
    Rend (hauteur, période, direction) du train qui domine.
    """
    flux, best, period, way = 0.0, 0.0, 8.0, None
    for h, t, d in trains:
        if not all(map(math.isfinite, (h, t, d))) or h <= 0 or t <= 0:
            continue
        k = min(1.0, max(0.0, (t - 9.0) / 7.0))
        g = 1 + (gain - 1) * k if gain > 1 else gain
        f = (h * reach(d, lo, hi) * g) ** 2 * t
        flux += f
        if f > best:
            best, period, way = f, t, d
    return FACE * 0.39 * G ** 0.2 * flux ** 0.4, period, way


def whole(trains, total):
    """Les trains, ramenés à la hauteur totale de la mer.

    Quand une houle change de rang, elle se trouve deux fois dans les données : sans cela, elle compterait double.
    """
    trains = [t for t in trains if all(map(math.isfinite, t))]
    both = math.sqrt(sum(t[0] ** 2 for t in trains))
    k = min(1.0, total / both) if both > 0 and math.isfinite(total) else 1.0
    return [(h * k, t, d) for h, t, d in trains]


def onshore(speed, frm, sea):
    """Vent en km/h : positif s'il vient de la mer, négatif s'il vient de terre. Un vent de côté gêne un peu."""
    a = math.radians(frm - sea)
    return speed * (math.cos(a) + 0.25 * abs(math.sin(a)))


def cover(low, mid, high):
    """Ciel couvert, en %. Les nuages hauts laissent passer le soleil."""
    return 100 * (1 - (1 - low / 100) * (1 - 0.8 * mid / 100) * (1 - 0.3 * high / 100))


def distance(a, b, c, d):
    """Kilomètres entre deux points."""
    p, q = math.radians(a), math.radians(c)
    x = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(d - b) / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))


def bearing(a, b, c, d):
    p, q, l = math.radians(a), math.radians(c), math.radians(d - b)
    return math.degrees(math.atan2(math.sin(l) * math.cos(q), math.cos(p) * math.sin(q) - math.sin(p) * math.cos(q) * math.cos(l))) % 360
