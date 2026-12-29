"""Les spots : ce qu'il faut savoir d'un endroit pour passer de la houle du large à la vague qui casse.

lat, lon   position
sea        cap vers le large, en degrés
lo, hi     d'où la houle peut venir (degrés vrais, dans le sens des aiguilles d'une montre) ; au-delà, elle s'affaiblit peu à peu
gain       ce que le fond fait de la houle : plus de 1 la concentre (canyon, récif du large), moins de 1 l'étale (pointe abritée)
tz         fuseau horaire
Les trois dernières valeurs sont des estimations, à corriger en comparant aux prévisions de surf.
"""
SPOTS = {
    # nom             lat       lon      sea   lo   hi  gain  fuseau
    "Hossegor":        (43.68, -1.44, 280, 240, 330, 1.05, "Europe/Paris"),
    "Nazare":          (39.612, -9.086, 285, 250, 330, 1.60, "Europe/Lisbon"),
    "JeffreysBay":     (-34.028, 24.931, 130, 110, 235, 0.80, "Africa/Johannesburg"),
    "Uluwatu":         (-8.817, 115.086, 290, 190, 290, 0.90, "Asia/Makassar"),
    "SnapperRocks":    (-28.163, 153.541, 40, 30, 170, 0.85, "Australia/Brisbane"),
    "Teahupoo":        (-17.847, -149.267, 215, 160, 255, 1.20, "Pacific/Tahiti"),
    "Pipeline":        (21.668, -158.051, 315, 270, 350, 1.05, "Pacific/Honolulu"),
    "Malibu":          (34.036, -118.678, 165, 150, 220, 0.75, "America/Los_Angeles"),
    "Lacanau":         (45.0, -1.21, 275, 230, 330, 0.85, "Europe/Paris"),
    "Mundaka":         (43.408, -2.694, 350, 295, 20, 0.80, "Europe/Madrid"),
    "AnchorPoint":     (30.545, -9.727, 270, 250, 345, 0.80, "Africa/Casablanca"),
    "PuertoEscondido": (15.85, -97.05, 210, 170, 250, 1.25, "America/Mexico_City"),
    "Chicama":         (-7.705, -79.452, 250, 190, 280, 0.65, "America/Lima"),
    "Cloudbreak":      (-17.886, 177.186, 230, 170, 265, 1.15, "Pacific/Fiji"),
    "Raglan":          (-37.82, 174.83, 320, 205, 320, 0.80, "Pacific/Auckland"),
    "PadangPadang":    (-8.81, 115.1, 310, 200, 300, 0.75, "Asia/Makassar"),
    "GLand":           (-8.71, 114.37, 260, 190, 265, 1.10, "Asia/Jakarta"),
    "LancesRight":     (-2.376, 99.86, 160, 150, 250, 0.85, "Asia/Jakarta"),
    "SaintLeu":        (-21.165, 55.285, 260, 190, 285, 0.90, "Indian/Reunion"),
    "Waikiki":         (21.276, -157.829, 200, 150, 225, 0.70, "Pacific/Honolulu"),
    "SunsetBeach":     (21.676, -158.04, 320, 280, 355, 1.10, "Pacific/Honolulu"),
    "Jaws":            (20.943, -156.297, 345, 300, 20, 1.45, "Pacific/Honolulu"),
    "Mavericks":       (37.492, -122.508, 295, 255, 330, 1.50, "America/Los_Angeles"),
    "ShipsternBluff":  (-43.209, 147.752, 200, 180, 260, 1.30, "Australia/Hobart"),
    "ThursoEast":      (58.599, -3.51, 335, 285, 10, 0.85, "Europe/London"),
    "Coxos":           (39.001, -9.427, 290, 255, 340, 1.00, "Europe/Lisbon"),
    "PuntaDeLobos":    (-34.424, -72.048, 280, 200, 295, 0.90, "America/Santiago"),
    "SkeletonBay":     (-22.938, 14.418, 300, 190, 300, 0.70, "Africa/Windhoek"),
    "Supertubos":      (39.343, -9.363, 225, 180, 280, 0.90, "Europe/Lisbon"),
    "CoteDesBasques":  (43.48, -1.57, 280, 250, 335, 0.75, "Europe/Paris"),
}
