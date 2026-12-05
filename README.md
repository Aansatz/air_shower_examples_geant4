# Atmospheric Cosmic Ray Air Shower Simulation & Statistical Analysis (Geant4 + Python)

Simulation and statistical analysis of **100 GeV primary cosmic ray air showers** (**electrons ($e^-$)**, **photons ($\gamma$)**, and **protons ($p$)**) in a **20-layer exponential atmosphere (0-20 km)** using **Geant4** (`FTFP_BERT`, batch mode) and **Python** (`pandas`, `numpy`, `matplotlib`).

## 1. Physical Model & Simulation
- **Atmosphere:** 20 layers (0-20 km, 1 km each), exponential density $\rho(h) = 1.225 \cdot e^{-h/8.5\text{ km}}\text{ kg/m}^3$ (`G4_AIR`).
- **Physics & Thresholds:** `FTFP_BERT` physics list, `/run/setCut 5 m`, recording charged steps with kinetic energy $E > 5\text{ MeV}$ from $\approx 19.99\text{ km}$ downward.

## 2. Quantitative Summary (20 Events per Primary at 100 GeV)
| Primary (100 GeV) | Events | Mean Steps/Event | Mean $X_{\max}$ (km) | $\sigma_{X_{\max}}$ (km) | $X_{\max}$ Range (km) | $e^-/e^+$ (%) | Muons (%) | Hadrons (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Electron ($e^-$)** | 20 | 25248.8 +/- 337.0 | 8.18 | 1.05 | 5.75 - 10.25 | 99.27 | 0.04 | 0.69 |
| **Photon ($\gamma$)** | 20 | 25069.5 +/- 600.3 | 7.40 | 1.67 | 4.75 - 10.25 | 99.29 | 0.04 | 0.68 |
| **Proton ($p$)** | 20 | 7591.4 +/- 4600.3 | 8.68 | 2.78 | 4.25 - 14.75 | 91.46 | 4.61 | 3.93 |

- Proton showers show larger $X_{\max}$ fluctuations ($\sigma = 2.78\text{ km}$) due to varying first-interaction depth and produce penetrating muons (4.61% of charged steps).

## 3. Repository Layout
- `geant4_csv/`: `shower.cc` and `CMakeLists.txt`
- `analysis/`: Python plotting and statistical scripts
- `data/`: `*_100GeV.csv` and `*_20ev.csv` (`event_id,x1,z1,x2,z2,pdg,energy_MeV`)
- `figures/en/` & `figures/tr/`: Annotated English and Turkish figures

---

## 5. Visual Results (English & Turkish)

### English Figures (`figures/en/`)
![100 GeV Air Showers (EN)](figures/en/air_showers_100GeV.png)
![Air Shower Analysis (EN)](figures/en/air_showers_analysis.png)
![20-Event Statistics (EN)](figures/en/air_showers_statistics_20ev.png)

### Turkish Figures (`figures/tr/`)
![100 GeV Hava Sağanakları (TR)](figures/tr/air_showers_100GeV.png)
![Hava Sağanağı Analizi (TR)](figures/tr/air_showers_analysis.png)
![20 Olay İstatistikleri (TR)](figures/tr/air_showers_statistics_20ev.png)

---

## 5. Visual Results (English & Turkish)

### English Figures (`figures/en/`)
![100 GeV Air Showers (EN)](figures/en/air_showers_100GeV.png)
![Air Shower Analysis (EN)](figures/en/air_showers_analysis.png)
![20-Event Statistics (EN)](figures/en/air_showers_statistics_20ev.png)

### Turkish Figures (`figures/tr/`)
![100 GeV Hava Sağanakları (TR)](figures/tr/air_showers_100GeV.png)
![Hava Sağanağı Analizi (TR)](figures/tr/air_showers_analysis.png)
![20 Olay İstatistikleri (TR)](figures/tr/air_showers_statistics_20ev.png)

## License & Citation

This repository is licensed under the **MIT License**.

If you use this code or simulation setup in your research, please cite:

> **Mehmet Cem ATEŞ** (2026). *air_shower_examples_geant4*. GitHub repository: `https://github.com/Aansatz/air_shower_examples_geant4` (ORCID: [0009-0008-0413-4838](https://orcid.org/0009-0008-0413-4838))
