"""The 101 regional measures and 3 global ones, averaged or summed over the hemispheres, in mm, mm2 and mm3."""
import numpy as np, pandas as pd
REGIONS = """bankssts caudalanteriorcingulate caudalmiddlefrontal cuneus entorhinal fusiform inferiorparietal inferiortemporal isthmuscingulate lateraloccipital lateralorbitofrontal
lingual medialorbitofrontal middletemporal parahippocampal paracentral parsopercularis parsorbitalis parstriangularis pericalcarine postcentral posteriorcingulate precentral precuneus
rostralanteriorcingulate rostralmiddlefrontal superiorfrontal superiorparietal superiortemporal supramarginal frontalpole temporalpole transversetemporal insula""".split()
KINDS = {"thickness": "CT_", "area": "SA_", "volume": "GV_"}
MAIN = [p + r for k, p in KINDS.items() for r in REGIONS if not (k == "area" and r == "entorhinal")]     # the 2022 charts have no area chart for this region
GLOBAL3 = ["total_volume", "mean_thickness", "total_area"]
GLOBAL4 = ["subcortical_gray", "white_matter", "ventricles", "cortex_and_white"]                          # 2022 charts only
assert len(REGIONS) == 34 and len(MAIN) == 101

def bilateral(thickness, area, volume):
    """Each argument: (left, right), people x 34 regions. Mean thickness is weighted by area; total area and volume are sums (as in P-0008)."""
    o = {}
    for (k, p), (l, r) in zip(KINDS.items(), (thickness, area, volume)):
        for j, n in enumerate(REGIONS):
            if p + n in MAIN: o[p + n] = (l[:, j] + r[:, j]) / 2
    A, T = np.hstack(area), np.hstack(thickness)
    o["total_volume"] = np.hstack(volume).sum(1); o["mean_thickness"] = (A * T).sum(1) / A.sum(1); o["total_area"] = A.sum(1)
    return pd.DataFrame(o)[MAIN + GLOBAL3]
