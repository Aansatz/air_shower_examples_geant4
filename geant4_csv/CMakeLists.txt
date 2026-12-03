cmake_minimum_required(VERSION 3.16)
project(AirShowerCSV)

find_package(Geant4 REQUIRED)
include(${Geant4_USE_FILE})

add_executable(shower_csv shower.cc)
target_link_libraries(shower_csv ${Geant4_LIBRARIES})
