import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

files = [
    ("electron_100GeV.csv", "100 GeV electron"),
    ("photon_100GeV.csv",   "100 GeV photon"),
    ("proton_100GeV.csv",   "100 GeV proton"),
]

fig, axes = plt.subplots(1, 3, figsize=(15, 9), dpi=300, facecolor="white")

print(f"{'Parçacık':<18} | {'Adım Sayısı':<12} | {'X_max Rakım (km)':<17} | {'Ort. Enerji (MeV)':<17}")
print("-" * 72)

for ax, (fname, title) in zip(axes, files):
    df = pd.read_csv(fname)
    counts, edges = np.histogram(df["z1"], bins=40, range=(0, 20))
    xmax_km = 0.5 * (edges[np.argmax(counts)] + edges[np.argmax(counts) + 1])
    print(f"{title:<18} | {len(df):<12} | {xmax_km:<17.2f} | {df['energy_MeV'].mean():<17.1f}")

    em = df[df["pdg"].abs() == 11]
    mu = df[df["pdg"].abs() == 13]
    hd = df[~df["pdg"].abs().isin([11, 13])]

    for sub, col, lw, alp in [(em, "#cc0000", 0.35, 0.25), (hd, "#0044cc", 0.5, 0.45), (mu, "#008800", 0.6, 0.6)]:
        if len(sub) > 0:
            segs = np.stack([sub[["x1", "z1"]].values, sub[["x2", "z2"]].values], axis=1)
            ax.add_collection(LineCollection(segs, colors=col, linewidths=lw, alpha=alp))

    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(0, 20)
    ax.set_xlabel("x [km]", fontsize=11)
    if ax == axes[0]:
        ax.set_ylabel("Yükseklik z [km]", fontsize=11)
    ax.text(0.55, 0.92, title, transform=ax.transAxes, fontsize=13, fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

plt.tight_layout()
plt.savefig("air_showers_100GeV.png", dpi=300)
print("\nGörsel kaydedildi: air_showers_100GeV.png")
