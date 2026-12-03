import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

files = [
    ("electron_100GeV.csv", "100 GeV Elektron (e-)", "#cc0000"),
    ("photon_100GeV.csv",   "100 GeV Foton (γ)",     "#ff8800"),
    ("proton_100GeV.csv",   "100 GeV Proton (p)",    "#0055cc"),
]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.8), dpi=300, facecolor="white")

print(f"{'Birincil Parçacık':<22} | {'e-/e+ (%)':<10} | {'Müon (%)':<10} | {'Hadron (%)':<10} | {'Zemin (<0.5km)':<14}")
print("-" * 78)

bins_z = np.linspace(0, 20, 41)
centers_z = 0.5 * (bins_z[:-1] + bins_z[1:])
bins_e = np.logspace(np.log10(5.0), np.log10(1e5), 45)

for fname, label, color in files:
    df = pd.read_csv(fname)
    n_tot = len(df)
    p_em = 100.0 * (df["pdg"].abs() == 11).sum() / n_tot
    p_mu = 100.0 * (df["pdg"].abs() == 13).sum() / n_tot
    p_hd = 100.0 * (~df["pdg"].abs().isin([11, 13])).sum() / n_tot
    n_ground = (df["z2"] < 0.5).sum()

    print(f"{label:<22} | {p_em:<10.1f} | {p_mu:<10.2f} | {p_hd:<10.2f} | {n_ground:<14}")

    # 1. Boylamsal Profil (Yükseklik - Aktivite)
    counts_z, _ = np.histogram(df["z1"], bins=bins_z)
    xmax_z = centers_z[np.argmax(counts_z)]
    ax1.plot(centers_z, counts_z, label=f"{label} ($X_{{max}} \\approx {xmax_z:.1f}$ km)", color=color, lw=2.2)
    ax1.fill_between(centers_z, counts_z, color=color, alpha=0.08)

    # 2. Kinetik Enerji Dağılımı (Log-Log)
    ax2.hist(df["energy_MeV"], bins=bins_e, histtype="step", lw=2.2, color=color, label=label)

# Sol grafik ayarları (20 km -> 0 km yönünde atmosfer derinliği)
ax1.invert_xaxis()
ax1.set_xlabel("Yükseklik z [km]  (Soldan sağa atmosfere giriş → Zemin)", fontsize=10.5)
ax1.set_ylabel("Yüklü Parçacık Adım Sayısı (E > 5 MeV)", fontsize=10.5)
ax1.set_title("Boylamsal Sağanak Profili (Longitudinal Profile)", fontsize=12, fontweight="bold")
ax1.grid(True, linestyle="--", alpha=0.4)
ax1.legend(frameon=True, fontsize=9.5)

# Sağ grafik ayarları
ax2.set_xscale("log")
ax2.set_yscale("log")
ax2.set_xlabel("Kinetik Enerji [MeV]", fontsize=10.5)
ax2.set_ylabel("Frekans (Adım Sayısı)", fontsize=10.5)
ax2.set_title("İkincil Parçacık Enerji Spektrumu", fontsize=12, fontweight="bold")
ax2.grid(True, which="both", linestyle="--", alpha=0.35)
ax2.legend(frameon=True, fontsize=9.5)

plt.tight_layout()
plt.savefig("air_showers_analiz.png", dpi=300)
print("\nGrafik kaydedildi: air_showers_analiz.png")
