# swell-meteo

Un petit fichier de prévisions pour 30 spots de surf dans le monde, refait quatre fois par jour : [`meteo.json`](meteo.json).

Il donne, toutes les 3 heures sur 5 jours et pour chaque spot :

| Champ | Contenu |
| --- | --- |
| `height` | hauteur estimée de la vague qui casse, en mètres |
| `period`, `swell` | période en secondes et direction de la houle principale |
| `wind`, `from` | vent en km/h et direction d'où il vient |
| `onshore` | vent de mer (positif) ou de terre (négatif), en km/h |
| `clouds`, `rain` | ciel couvert en %, pluie en mm par heure |
| `tz` | décalage avec l'heure UTC, en minutes |

`start` est l'heure de la première valeur (secondes depuis 1970, UTC) et `step` l'écart entre deux valeurs, en secondes.

## Limites

La vague est une estimation, calculée à partir de la houle du large et de l'orientation du spot. **Ne vous en servez pas pour décider d'aller à l'eau ou de naviguer.**

## Données

Modèles GFS et GFS-Wave de la [NOAA](https://registry.opendata.aws/noaa-gfs-bdp-pds/), publiés librement. La NOAA ne participe pas à ce projet et ne le soutient pas.

## Lancer à la main

```
pip install -r requirements.txt
python test_surf.py
python meteo.py meteo.json
```
