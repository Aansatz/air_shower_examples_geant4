import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

# 1. 100 GeV 3-panel shower tracks
files_100 = [
    ("electron_100GeV.csv", "100 GeV electron"),
    ("photon_100GeV.csv",   "100 GeV photon"),
    ("proton_100GeV.csv",   "100 GeV proton"),
]

fig, axes = plt.subplots(1, 3, figsize=(15, 9), dpi=300, facecolor="white")
for ax, (fname, title) in zip(axes, files_100):
    df = pd.read_csv(fname)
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
        ax.set_ylabel("Altitude z [km]", fontsize=11)
    ax.text(0.55, 0.92, title, transform=ax.transAxes, fontsize=13, fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

plt.tight_layout()
plt.savefig("air_showers_100GeV_en.png", dpi=300)
plt.close(fig)

# 2. Single-event longitudinal profile & energy spectrum
files_100_c = [
    ("electron_100GeV.csv", "100 GeV Electron (e-)", "#cc0000"),
    ("photon_100GeV.csv",   "100 GeV Photon (γ)",   "#ff8800"),
    ("proton_100GeV.csv",   "100 GeV Proton (p)",   "#0055cc"),
]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.8), dpi=300, facecolor="white")
bins_z = np.linspace(0, 20, 41)
centers_z = 0.5 * (bins_z[:-1] + bins_z[1:])
bins_e = np.logspace(np.log10(5.0), np.log10(1e5), 45)

for fname, label, color in files_100_c:
    df = pd.read_csv(fname)
    counts_z, _ = np.histogram(df["z1"], bins=bins_z)
    xmax_z = centers_z[np.argmax(counts_z)]
    ax1.plot(centers_z, counts_z, label=f"{label} ($X_{{max}} \\approx {xmax_z:.1f}$ km)", color=color, lw=2.2)
    ax1.fill_between(centers_z, counts_z, color=color, alpha=0.08)
    ax2.hist(df["energy_MeV"], bins=bins_e, histtype="step", lw=2.2, color=color, label=label)

ax1.invert_xaxis()
ax1.set_xlabel("Altitude z [km]  (Entry → Ground)", fontsize=10.5)
ax1.set_ylabel("Charged Particle Steps (E > 5 MeV)", fontsize=10.5)
ax1.set_title("Longitudinal Shower Profile", fontsize=12, fontweight="bold")
ax1.grid(True, linestyle="--", alpha=0.4)
ax1.legend(frameon=True, fontsize=9.5)

ax2.set_xscale("log")
ax2.set_yscale("log")
ax2.set_xlabel("Kinetic Energy [MeV]", fontsize=10.5)
ax2.set_ylabel("Frequency (Step Count)", fontsize=10.5)
ax2.set_title("Secondary Particle Energy Spectrum", fontsize=12, fontweight="bold")
ax2.grid(True, which="both", linestyle="--", alpha=0.35)
ax2.legend(frameon=True, fontsize=9.5)

plt.tight_layout()
plt.savefig("air_showers_analysis_en.png", dpi=300)
plt.close(fig)

# 3. 20-event statistics & X_max fluctuation
files_20 = [
    ("electron_20ev.csv", "100 GeV Electron (e-)", "#cc0000"),
    ("photon_20ev.csv",   "100 GeV Photon (γ)",   "#ff8800"),
    ("proton_20ev.csv",   "100 GeV Proton (p)",   "#0055cc"),
]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.2), dpi=300, facecolor="white")

for fname, label, color in files_20:
    df = pd.read_csv(fname)
    profiles = []
    xmax_list = []
    for _, grp in df.groupby("event_id"):
        counts, _ = np.histogram(grp["z1"], bins=bins_z)
        profiles.append(counts)
        xmax_list.append(centers_z[np.argmax(counts)])
    profiles = np.array(profiles)
    mean_prof = profiles.mean(axis=0)
    std_prof = profiles.std(axis=0)
    xmax_arr = np.array(xmax_list)
    mean_xmax = xmax_arr.mean()
    std_xmax = xmax_arr.std()

    ax1.plot(centers_z, mean_prof, lw=2.2, color=color,
             label=f"{label}: $X_{{max}} = {mean_xmax:.2f} \\pm {std_xmax:.2f}$ km")
    ax1.fill_between(centers_z, np.maximum(0, mean_prof - std_prof), mean_prof + std_prof,
                     color=color, alpha=0.14)

    ev_idx = np.arange(1, len(xmax_arr) + 1)
    ax2.plot(ev_idx, xmax_arr, marker="o", markersize=5, lw=1.2, alpha=0.8, color=color, label=label)
    ax2.axhline(mean_xmax, linestyle="--", lw=1.4, color=color, alpha=0.85)

ax1.invert_xaxis()
ax1.set_xlabel("Altitude z [km]  (Entry → Ground)", fontsize=10.5)
ax1.set_ylabel("Mean Steps per Event (±1σ)", fontsize=10.5)
ax1.set_title("20-Event Mean — Longitudinal Shower Profile", fontsize=11.5, fontweight="bold")
ax1.grid(True, linestyle="--", alpha=0.4)
ax1.legend(frameon=True, fontsize=9)

ax2.set_xlabel("Event Number (Event ID)", fontsize=10.5)
ax2.set_ylabel("Shower Maximum Altitude $X_{max}$ [km]", fontsize=10.5)
ax2.set_title("Event-to-Event $X_{max}$ Fluctuation (Dashed: Mean)", fontsize=11.5, fontweight="bold")
ax2.set_ylim(0, 20)
ax2.set_xticks(np.arange(1, 21, 2))
ax2.grid(True, linestyle="--", alpha=0.4)
ax2.legend(frameon=True, fontsize=9.5)

plt.tight_layout()
plt.savefig("air_showers_statistics_20ev_en.png", dpi=300)
plt.close(fig)
print("English plots generated.")
