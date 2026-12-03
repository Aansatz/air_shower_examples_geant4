#include <cmath>
#include <fstream>
#include <iostream>
#include <string>
#include "G4RunManager.hh"
#include "G4UImanager.hh"
#include "FTFP_BERT.hh"
#include "G4VUserDetectorConstruction.hh"
#include "G4NistManager.hh"
#include "G4Box.hh"
#include "G4LogicalVolume.hh"
#include "G4PVPlacement.hh"
#include "G4SystemOfUnits.hh"
#include "G4VUserPrimaryGeneratorAction.hh"
#include "G4UserSteppingAction.hh"
#include "G4Step.hh"
#include "G4Event.hh"
#include "G4ParticleGun.hh"
#include "G4ParticleTable.hh"

class AtmosphereDetector : public G4VUserDetectorConstruction {
public:
  G4VPhysicalVolume* Construct() override {
    auto* nist = G4NistManager::Instance();
    auto* vacuum = nist->FindOrBuildMaterial("G4_Galactic");

    auto* solidWorld = new G4Box("World", 5.*km, 5.*km, 11.*km);
    auto* logicWorld = new G4LogicalVolume(solidWorld, vacuum, "World");
    auto* physWorld = new G4PVPlacement(nullptr, G4ThreeVector(), logicWorld, "World", nullptr, false, 0);

    const int nLayers = 20;
    const double layerThickness = 1.0 * km;
    const double rho0 = 1.225 * kg/m3;
    const double scaleHeight = 8.5 * km;

    for (int i = 0; i < nLayers; ++i) {
      double hMid = (i + 0.5) * layerThickness;
      double density = rho0 * std::exp(-hMid / scaleHeight);
      auto* layerAir = nist->BuildMaterialWithNewDensity("Air_" + std::to_string(i), "G4_AIR", density);
      auto* solidLayer = new G4Box("Layer_" + std::to_string(i), 5.*km, 5.*km, 0.5 * layerThickness);
      auto* logicLayer = new G4LogicalVolume(solidLayer, layerAir, "Logic_" + std::to_string(i));
      new G4PVPlacement(nullptr, G4ThreeVector(0., 0., -10.0*km + hMid), logicLayer, "Phys_" + std::to_string(i), logicWorld, false, i);
    }
    return physWorld;
  }
};

class ShowerGenerator : public G4VUserPrimaryGeneratorAction {
  G4ParticleGun* fGun;
public:
  ShowerGenerator(const std::string& pName, double energyGeV) {
    fGun = new G4ParticleGun(1);
    auto* particle = G4ParticleTable::GetParticleTable()->FindParticle(pName);
    fGun->SetParticleDefinition(particle);
    fGun->SetParticleEnergy(energyGeV * GeV);
    fGun->SetParticlePosition(G4ThreeVector(0., 0., 9.99*km));
    fGun->SetParticleMomentumDirection(G4ThreeVector(0., 0., -1.));
  }
  ~ShowerGenerator() override { delete fGun; }
  void GeneratePrimaries(G4Event* event) override { fGun->GeneratePrimaryVertex(event); }
};

class ShowerSteppingAction : public G4UserSteppingAction {
  std::ofstream& fOut;
public:
  explicit ShowerSteppingAction(std::ofstream& out) : fOut(out) {}
  void UserSteppingAction(const G4Step* step) override {
    auto* track = step->GetTrack();
    if (track->GetDefinition()->GetPDGCharge() == 0) return;
    double eKin = step->GetPreStepPoint()->GetKineticEnergy() / MeV;
    if (eKin < 5.0) return;

    const G4Event* evt = G4RunManager::GetRunManager()->GetCurrentEvent();
    int eventId = evt ? evt->GetEventID() : 0;

    auto p1 = step->GetPreStepPoint()->GetPosition();
    auto p2 = step->GetPostStepPoint()->GetPosition();
    int pdg = track->GetDefinition()->GetPDGEncoding();
    fOut << eventId << ","
         << p1.x()/km << "," << (p1.z() + 10.*km)/km << ","
         << p2.x()/km << "," << (p2.z() + 10.*km)/km << ","
         << pdg << "," << eKin << "\n";
  }
};

int main(int argc, char** argv) {
  std::string particle = (argc > 1) ? argv[1] : "e-";
  double energyGeV     = (argc > 2) ? std::stod(argv[2]) : 100.0;
  int nEvents          = (argc > 3) ? std::stoi(argv[3]) : 20;
  std::string outName  = (argc > 4) ? argv[4] : "shower_stats.csv";

  std::ofstream outFile(outName);
  outFile << "event_id,x1,z1,x2,z2,pdg,energy_MeV\n";

  auto* runManager = new G4RunManager();
  runManager->SetUserInitialization(new AtmosphereDetector());
  runManager->SetUserInitialization(new FTFP_BERT());
  runManager->SetUserAction(new ShowerGenerator(particle, energyGeV));
  runManager->SetUserAction(new ShowerSteppingAction(outFile));
  runManager->Initialize();

  auto* UI = G4UImanager::GetUIpointer();
  UI->ApplyCommand("/run/setCut 5 m");
  UI->ApplyCommand("/run/beamOn " + std::to_string(nEvents));

  outFile.close();
  delete runManager;
  std::cout << "Tamamlandi (" << nEvents << " olay): " << outName << std::endl;
  return 0;
}
