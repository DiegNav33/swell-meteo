import math
import unittest

from spots import SPOTS
from surf import away, breaking, cover, onshore, whole


class Surf(unittest.TestCase):
    def test_secteur_qui_passe_par_le_nord(self):
        self.assertEqual(away(5, 295, 20), 0)
        self.assertEqual(away(350, 295, 20), 0)
        self.assertEqual(away(40, 295, 20), 20)
        self.assertEqual(away(285, 295, 20), 10)

    def test_oahu_29_decembre_2026(self):
        # service météo américain : 10 à 14 pieds sur la côte nord, 3,0 à 4,3 m
        h, t, _ = breaking([(2.7, 15.5, 340)], *SPOTS["Pipeline"][3:6])
        self.assertTrue(3.0 < h < 4.4, h)
        self.assertEqual(t, 15.5)

    def test_houle_de_cote(self):
        face = breaking([(2, 14, 280)], 240, 330, 1)[0]
        side = breaking([(2, 14, 30)], 240, 330, 1)[0]
        self.assertLess(side, face * .4)

    def test_mer_plate_et_valeurs_absentes(self):
        self.assertEqual(breaking([(0, 0, 0), (float("nan"),) * 3], 0, 90, 1), (0, 8.0, None))

    def test_une_houle_donnee_deux_fois(self):
        # Hossegor, prévision du 29 décembre 2026 à 78 h
        once = breaking([(4.1, 13.5, 291)], 240, 330, 1)[0]
        twice = breaking(whole([(4.3, 13.5, 291), (3.9, 13.6, 295), (float("nan"),) * 3], 4.1), 240, 330, 1)[0]
        self.assertAlmostEqual(once, twice, 1)
        self.assertEqual(whole([(1, 9, 0)], 2), [(1, 9, 0)])

    def test_vent(self):
        self.assertAlmostEqual(onshore(20, 280, 280), 20)
        self.assertAlmostEqual(onshore(20, 100, 280), -20)
        self.assertAlmostEqual(onshore(20, 10, 280), 5)

    def test_ciel(self):
        self.assertEqual(cover(0, 0, 0), 0)
        self.assertEqual(cover(100, 0, 0), 100)
        self.assertLess(cover(0, 0, 100), 31)

    def test_spots(self):
        self.assertEqual(len(SPOTS), 30)
        for name, (lat, lon, sea, lo, hi, gain, tz) in SPOTS.items():
            self.assertLess(away(sea, lo, hi), 15, name)
            self.assertTrue(.5 <= gain <= 1.7 and math.isfinite(lat + lon) and "/" in tz, name)


if __name__ == "__main__":
    unittest.main()
