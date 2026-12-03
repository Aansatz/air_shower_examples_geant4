import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

base_dir = os.path.expanduser("~/geant4/air_shower_csv/build")
out_en = "/mnt/c/Users/mcema/Desktop/air_shower_sonuclar/en"
out_tr = "/mnt/c/Users/mcema/Desktop/air_shower_sonuclar/tr"
os.makedirs(out_en, exist_ok=True)
os.makedirs(out_tr, exist_ok=True)

files_100 = [
    ("electron_100GeV.csv", "100 GeV electron", "100 GeV elektron"),
    ("photon_100GeV.csv",   "100 GeV photon",   "100 GeV foton"),
    ("proton_100GeV.csv",   "100 GeV proton",   "100 GeV proton"),
]

files_100_c = [
    ("electron_100GeV.csv", "100 GeV Electron (e-)", "100 GeV Elektron (e-)", "#cc0000"),
    ("photon_100GeV.csv",   "100 GeV Photon (γ)",   "100 GeV Foton (γ)",     "#ff8800"),
    ("proton_100GeV.csv",   "100 GeV Proton (p)",   "100 GeV Proton (p)",    "#0055cc"),
]

files_20 = [
    ("electron_20ev.csv", "100 GeV Electron (e-)", "100 GeV Elektron (e-)", "#cc0000"),
    ("photon_20ev.csv",   "100 GeV Photon (γ)",   "100 GeV Foton (γ)",     "#ff8800"),
    ("proton_20ev.csv",   "100 GeV Proton (p)",   "100 GeV Proton (p)",    "#0055cc"),
]

bins_z = np.linspace(0, 20, 41)
centers_z = 0.5 * (bins_z[:-1] + bins_z[1:])
bins_e = np.logspace(np.log10(5.0), np.log10(1e5), 45)

# 20-olay istatistiklerini hesapla
stats_20 = []
for fname, lbl_en, lbl_tr, col in files_20:
    df = pd.read_csv(os.path.join(base_dir, fname))
    profiles, xmax_list = [], []
    for _, grp in df.groupby("event_id"):
        counts, _ = np.histogram(grp["z1"], bins=bins_z)
        profiles.append(counts)
        xmax_list.append(centers_z[np.argmax(counts)])
    profiles = np.array(profiles)
    xmax_arr = np.array(xmax_list)
    stats_20.append({
        "lbl_en": lbl_en, "lbl_tr": lbl_tr, "col": col,
        "mean_prof": profiles.mean(axis=0),
        "std_prof": profiles.std(axis=0),
        "xmax_arr": xmax_arr,
        "mean_xmax": xmax_arr.mean(),
        "std_xmax": xmax_arr.std(),
    })

def build_set(lang="en"):
    is_en = (lang == "en")
    out_dir = out_en if is_en else out_tr

    # --- 1) 100 GeV Tracks ---
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 10.2), dpi=300, facecolor="white")
    for ax, (fname, t_en, t_tr) in zip(axes, files_100):
        df = pd.read_csv(os.path.join(base_dir, fname))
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
            ax.set_ylabel("Altitude z [km]" if is_en else "Yükseklik z [km]", fontsize=11)
        ax.text(0.52, 0.93, t_en if is_en else t_tr, transform=ax.transAxes, fontsize=12.5, fontweight="bold")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.suptitle(
        "Geant4 (FTFP_BERT) — 100 GeV Air Showers in 20-Layer Atmosphere (0–20 km)" if is_en else
        "Geant4 (FTFP_BERT) — 20 Katmanlı Atmosferde (0–20 km) 100 GeV Hava Sağanakları",
        fontsize=14, fontweight="bold", y=0.98
    )
    note_1 = (
        "Note: Charged tracks (E > 5 MeV) in exponential air density ρ(h) = 1.225·exp(-h/8.5 km) kg/m³. "
        "Red: e⁻/e⁺ cascades; Green: muons; Blue: charged hadrons." if is_en else
        "Not: Üstel yoğunluklu ρ(h) = 1.225·exp(-h/8.5 km) kg/m³ atmosferde yüklü izler (E > 5 MeV). "
        "Kırmızı: e⁻/e⁺ sağanağı; Yeşil: müonlar; Mavi: yüklü hadronlar."
    )
    fig.text(0.5, 0.015, note_1, ha="center", fontsize=9.5, style="italic",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#f6f8fa", edgecolor="#d0d7de"))
    plt.tight_layout(rect=[0, 0.045, 1, 0.95])
    plt.savefig(os.path.join(out_dir, "air_showers_100GeV.png"), dpi=300)
    plt.close(fig)

    # --- 2) Single-Event Longitudinal Profile & Energy Spectrum ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.8), dpi=300, facecolor="white")
    for fname, l_en, l_tr, col in files_100_c:
        df = pd.read_csv(os.path.join(base_dir, fname))
        counts_z, _ = np.histogram(df["z1"], bins=bins_z)
        xmax_z = centers_z[np.argmax(counts_z)]
        lbl = l_en if is_en else l_tr
        ax1.plot(centers_z, counts_z, label=f"{lbl} ($X_{{max}} \\approx {xmax_z:.1f}$ km)", color=col, lw=2.2)
        ax1.fill_between(centers_z, counts_z, color=col, alpha=0.08)
        ax2.hist(df["energy_MeV"], bins=bins_e, histtype="step", lw=2.2, color=col, label=lbl)

    ax1.invert_xaxis()
    ax1.set_xlabel("Altitude z [km]  (Entry → Ground)" if is_en else "Yükseklik z [km]  (Atmosfere Giriş → Zemin)", fontsize=10.5)
    ax1.set_ylabel("Charged Particle Steps (E > 5 MeV)" if is_en else "Yüklü Parçacık Adım Sayısı (E > 5 MeV)", fontsize=10.5)
    ax1.set_title("Longitudinal Shower Profile" if is_en else "Boylamsal Sağanak Profili", fontsize=12, fontweight="bold")
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(frameon=True, fontsize=9)

    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set_xlabel("Kinetic Energy [MeV]" if is_en else "Kinetik Enerji [MeV]", fontsize=10.5)
    ax2.set_ylabel("Frequency (Step Count)" if is_en else "Frekans (Adım Sayısı)", fontsize=10.5)
    ax2.set_title("Secondary Particle Energy Spectrum" if is_en else "İkincil Parçacık Enerji Spektrumu", fontsize=12, fontweight="bold")
    ax2.grid(True, which="both", linestyle="--", alpha=0.35)
    ax2.legend(frameon=True, fontsize=9)

    note_2 = (
        "Summary (100 GeV single event): EM showers peak sharply in mid-altitude; "
        "proton shower extends to ground via penetrating muons and reaches higher step energies." if is_en else
        "Özet (100 GeV tek olay): EM sağanaklar orta rakımda keskin tepe yapar; "
        "proton sağanağı nüfuz eden müonlarla zemine ulaşır ve yüksek enerjilere uzanır."
    )
    fig.text(0.5, 0.015, note_2, ha="center", fontsize=9.5, style="italic",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#f6f8fa", edgecolor="#d0d7de"))
    plt.tight_layout(rect=[0, 0.06, 1, 0.98])
    plt.savefig(os.path.join(out_dir, "air_showers_analysis.png"), dpi=300)
    plt.close(fig)

    # --- 3) 20-Event Statistics & X_max Fluctuation ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.8, 7.0), dpi=300, facecolor="white")
    for st in stats_20:
        lbl = st["lbl_en"] if is_en else st["lbl_tr"]
        col = st["col"]
        ax1.plot(centers_z, st["mean_prof"], lw=2.2, color=col,
                 label=f"{lbl}: $X_{{max}} = {st['mean_xmax']:.2f} \\pm {st['std_xmax']:.2f}$ km")
        ax1.fill_between(centers_z, np.maximum(0, st["mean_prof"] - st["std_prof"]),
                         st["mean_prof"] + st["std_prof"], color=col, alpha=0.14)
        ev_idx = np.arange(1, len(st["xmax_arr"]) + 1)
        ax2.plot(ev_idx, st["xmax_arr"], marker="o", markersize=5, lw=1.2, alpha=0.8, color=col, label=lbl)
        ax2.axhline(st["mean_xmax"], linestyle="--", lw=1.4, color=col, alpha=0.85)

    ax1.invert_xaxis()
    ax1.set_xlabel("Altitude z [km]  (Entry → Ground)" if is_en else "Yükseklik z [km]  (Atmosfere Giriş → Zemin)", fontsize=10.5)
    ax1.set_ylabel("Mean Steps per Event (±1σ)" if is_en else "Olay Başına Ortalama Adım Sayısı (±1σ)", fontsize=10.5)
    ax1.set_title("20-Event Mean — Longitudinal Profile" if is_en else "20 Olay Ortalaması — Boylamsal Profil", fontsize=11.5, fontweight="bold")
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(frameon=True, fontsize=8.8)

    ax2.set_xlabel("Event Number (Event ID)" if is_en else "Olay Numarası (Event ID)", fontsize=10.5)
    ax2.set_ylabel("Shower Maximum Altitude $X_{max}$ [km]" if is_en else "Sağanak Maksimum Yüksekliği $X_{max}$ [km]", fontsize=10.5)
    ax2.set_title("Event-to-Event $X_{max}$ Fluctuation (Dashed: Mean)" if is_en else "Olaydan Olaya $X_{max}$ Flütuasyonu (Kesikli: Ortalama)", fontsize=11.5, fontweight="bold")
    ax2.set_ylim(0, 20)
    ax2.set_xticks(np.arange(1, 21, 2))
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(frameon=True, fontsize=9)

    note_3 = (
        "20-Event X_max (100 GeV): e⁻ = 8.18 ± 1.05 km, γ = 7.40 ± 1.67 km, proton = 8.68 ± 2.78 km "
        "(larger hadronic fluctuation due to varying first-interaction depth)." if is_en else
        "20 Olay X_max (100 GeV): e⁻ = 8.18 ± 1.05 km, γ = 7.40 ± 1.67 km, proton = 8.68 ± 2.78 km "
        "(ilk etkileşim derinliğindeki değişim nedeniyle protonda daha geniş flütuasyon)."
    )
    fig.text(0.5, 0.015, note_3, ha="center", fontsize=9.2, style="italic",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#f6f8fa", edgecolor="#d0d7de"))
    plt.tight_layout(rect=[0, 0.06, 1, 0.98])
    plt.savefig(os.path.join(out_dir, "air_showers_statistics_20ev.png"), dpi=300)
    plt.close(fig)

build_set("en")
build_set("tr")
print("Metinli İngilizce ve Türkçe grafikler kaydedildi: en/ ve tr/")
