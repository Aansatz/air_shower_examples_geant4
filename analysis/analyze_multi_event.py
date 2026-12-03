import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

datasets = [
    ("electron_20ev.csv", "100 GeV Elektron (e-)", "#cc0000"),
    ("photon_20ev.csv",   "100 GeV Foton (γ)",     "#ff8800"),
    ("proton_20ev.csv",   "100 GeV Proton (p)",    "#0055cc"),
]

bins_z = np.linspace(0, 20, 41)
centers_z = 0.5 * (bins_z[:-1] + bins_z[1:])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.8), dpi=300, facecolor="white")

print(f"{'Parçacık':<22} | {'Olay':<5} | {'Ort. Adım/Olay':<15} | {'Ort. X_max (km)':<16} | {'Std. Sapma σ (km)':<17}")
print("-" * 96)

for fname, label, color in datasets:
    df = pd.read_csv(fname)
    n_events = df["event_id"].nunique()
    mean_steps = len(df) / max(n_events, 1)

    xmax_per_event = []
    profiles = []

    for ev_id, grp in df.groupby("event_id"):
        counts, _ = np.histogram(grp["z1"], bins=bins_z)
        profiles.append(counts)
        xmax_val = centers_z[np.argmax(counts)]
        xmax_per_event.append(xmax_val)

    profiles = np.array(profiles)
    mean_prof = profiles.mean(axis=0)
    std_prof = profiles.std(axis=0)

    xmax_arr = np.array(xmax_per_event)
    mean_xmax = xmax_arr.mean()
    std_xmax = xmax_arr.std()

    print(f"{label:<22} | {n_events:<5} | {mean_steps:<15.1f} | {mean_xmax:<16.2f} | {std_xmax:<17.2f}")

    # Sol panel: 20 olay ortalamasi ve ±1 sigma bandi
    ax1.plot(centers_z, mean_prof, lw=2.2, color=color,
             label=f"{label}: $X_{{max}} = {mean_xmax:.2f} \\pm {std_xmax:.2f}$ km")
    ax1.fill_between(centers_z, np.maximum(0, mean_prof - std_prof), mean_prof + std_prof,
                     color=color, alpha=0.14)

    # Sag panel: Her olayin X_max degeri ve ortalama yatay cizgi
    ev_indices = np.arange(1, len(xmax_arr) + 1)
    ax2.plot(ev_indices, xmax_arr, marker="o", markersize=4.5, lw=1.2, alpha=0.75, color=color, label=label)
    ax2.axhline(mean_xmax, linestyle="--", lw=1.4, color=color, alpha=0.85)

ax1.invert_xaxis()
ax1.set_xlabel("Yükseklik z [km]  (Soldan sağa atmosfere giriş → Zemin)", fontsize=10.5)
ax1.set_ylabel("Olay Başına Ortalama Adım Sayısı (±1σ)", fontsize=10.5)
ax1.set_title("20 Olay Ortalaması — Boylamsal Sağanak Profili", fontsize=12, fontweight="bold")
ax1.grid(True, linestyle="--", alpha=0.4)
ax1.legend(frameon=True, fontsize=9)

ax2.set_xlabel("Olay Numarası (Event ID)", fontsize=10.5)
ax2.set_ylabel("Sağanak Maksimum Yüksekliği $X_{max}$ [km]", fontsize=10.5)
ax2.set_title("Olaydan Olaya $X_{max}$ Flütuasyonu (Kesikli: Ortalama)", fontsize=12, fontweight="bold")
ax2.set_ylim(0, 20)
ax2.grid(True, linestyle="--", alpha=0.4)
ax2.legend(frameon=True, fontsize=9.5)

plt.tight_layout()
plt.savefig("air_showers_istatistik_20ev.png", dpi=300)
print("\nİstatistik grafiği kaydedildi: air_showers_istatistik_20ev.png")
