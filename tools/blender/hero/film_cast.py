"""Who is in the film cast: the face, body and clothes of each person (look numbers only; film.py and film_rig.py build them)."""
import film_rig

SUDHA = dict(
    kind="saree", hair="bun", macro=dict(gender=0.0, age=0.56, weight=0.64, muscle=0.40, height=0.40, proportions=0.6), head=1.75, eye=1.64,
    face={"head-round": 0.70, "head-fat-incr": 0.30, "*-cheek-volume-incr": 0.65, "nose-scale-vert-decr": 0.85, "nose-point-up": 0.45, "nose-scale-horiz-decr": 0.15,
          "mouth-scale-horiz-incr": 0.35, "mouth-lowerlip-volume-incr": 0.05, "mouth-upperlip-height-decr": 0.15, "mouth-angles-up": 0.45, "mouth-dimples-in": 0.3,
          "*-eye-height2-incr": 0.75, "*-eye-height1-incr": 0.5, "*-eye-height3-incr": 0.5, "*-eye-bag-decr": 0.6, "head-scale-vert-decr": 0.25},
    skin_rgb=(0.42, 0.190, 0.095), lip_rgb=(0.36, 0.070, 0.062), blush=0.60, brow=0.0034, hair_rgb=(0.020, 0.014, 0.012), grey=0.75,
    cloth=(0.80, 0.27, 0.008), trim=(0.36, 0.006, 0.045), blouse=(0.36, 0.006, 0.045), motif=(0.36, 0.006, 0.045))

EYES = {"*-eye-height2-incr": 0.75, "*-eye-height1-incr": 0.5, "*-eye-height3-incr": 0.5, "*-eye-bag-decr": 0.6}

OFFICER = dict(
    kind="saree", hair="bun", macro=dict(gender=0.0, age=0.50, weight=0.46, muscle=0.45, height=0.5, proportions=0.7), head=1.68, eye=1.60,
    face={"head-oval": 0.5, "head-round": 0.25, "*-cheek-volume-incr": 0.35, "nose-scale-vert-decr": 0.65, "nose-point-up": 0.35, "nose-scale-horiz-decr": 0.35,
          "mouth-scale-horiz-incr": 0.15, "mouth-angles-up": 0.5, **EYES},
    skin_rgb=(0.50, 0.245, 0.130), lip_rgb=(0.42, 0.075, 0.075), blush=0.50, brow=0.0032, hair_rgb=(0.012, 0.009, 0.008), glasses=True, frame_rgb=(0.05, 0.012, 0.010),
    cloth=(0.03, 0.12, 0.42), trim=(0.75, 0.45, 0.08), blouse=(0.75, 0.45, 0.08))
BETA = dict(
    kind="shirt", hair="short", macro=dict(gender=1.0, age=0.48, weight=0.50, muscle=0.50, height=0.6, proportions=0.7), head=1.64, eye=1.58,
    face={"head-oval": 0.35, "head-round": 0.2, "*-cheek-volume-incr": 0.45, "nose-scale-vert-decr": 0.6, "nose-scale-horiz-decr": 0.15, "mouth-angles-up": 0.4, **EYES},
    skin_rgb=(0.40, 0.185, 0.095), lip_rgb=(0.36, 0.105, 0.080), blush=0.40, beard=0.25, brow=0.0048, hair_rgb=(0.010, 0.008, 0.008), glasses=True, moustache=(0.012, 0.009, 0.008),
    cloth=(0.02, 0.30, 0.34), trim=(0.85, 0.85, 0.80), legs=(0.035, 0.05, 0.11))
PADOSI = dict(
    kind="shirt", hair="short", macro=dict(gender=1.0, age=0.70, weight=0.78, muscle=0.40, height=0.45, proportions=0.4), head=1.68, eye=1.54,
    face={"head-round": 0.6, "head-fat-incr": 0.5, "*-cheek-volume-incr": 0.6, "nose-scale-vert-decr": 0.5, "nose-scale-horiz-incr": 0.35, "mouth-angles-up": 0.25, **EYES},
    skin_rgb=(0.32, 0.145, 0.075), lip_rgb=(0.28, 0.085, 0.065), blush=0.3, beard=0.10, brow=0.0050, brow_rgb=(0.05, 0.045, 0.042), hair_rgb=(0.075, 0.068, 0.064), grey=0.9, recede=0.42, full=0.008, teeth_back=0.12,
    moustache=(0.085, 0.078, 0.072), cloth=(0.78, 0.74, 0.62), trim=(0.45, 0.35, 0.22), legs=(0.16, 0.10, 0.06), pocket=True)
THUG = dict(
    kind="shirt", hair="hood", macro=dict(gender=1.0, age=0.47, weight=0.42, muscle=0.50, height=0.6, proportions=0.6), head=1.62, eye=1.38,
    face={"head-oval": 0.4, "head-triangular": 0.3, "nose-scale-vert-decr": 0.15, "nose-hump-incr": 0.3, "mouth-scale-horiz-incr": 0.4, "mouth-angles-up": 0.3, "*-eye-height2-incr": 0.45, "*-eye-bag-incr": 0.2},
    skin_rgb=(0.38, 0.185, 0.100), lip_rgb=(0.32, 0.100, 0.080), blush=0.15, beard=0.45, brow=0.0056, hair_rgb=(0.010, 0.008, 0.008),
    cloth=(0.055, 0.055, 0.07), trim=(0.12, 0.12, 0.14), legs=(0.02, 0.02, 0.025))

CAST = {"sudha": SUDHA, "officer": OFFICER, "beta": BETA, "padosi": PADOSI, "thug": THUG}


def cast(nm, _c=None, loc=(0, 0, 0), turn=0.0):
    return film_rig.actor(nm, CAST[nm], loc, turn)
