# Builds the SEAL-Python extension module against the static SEAL library made by ci/build_seal.py, and installs it as
# ckksml_seal/seal.<ext>. The sources are those of SEAL-Python at SEAL_PYTHON_TAG (versions.env); only the package
# name differs, so the module loads as ckksml_seal.seal.
cmake_minimum_required(VERSION 3.20)
project(ckksml_seal LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

file(STRINGS "${CMAKE_CURRENT_SOURCE_DIR}/versions.env" _pin REGEX "^SEAL_TAG=")
string(REGEX REPLACE "^SEAL_TAG=v" "" SEAL_VERSION "${_pin}")

set(SEAL_PYTHON_SRC "${CMAKE_CURRENT_SOURCE_DIR}/build-src/SEAL-Python" CACHE PATH
    "SEAL-Python sources (fetched by ci/build_seal.py)")
if(NOT EXISTS "${SEAL_PYTHON_SRC}/src/wrapper.cpp")
    message(FATAL_ERROR "SEAL-Python sources not found in ${SEAL_PYTHON_SRC}: run ci/build_seal.py first")
endif()

find_package(SEAL ${SEAL_VERSION} EXACT REQUIRED)
find_package(Python 3.12 REQUIRED COMPONENTS Interpreter Development.Module)
set(PYBIND11_FINDPYTHON ON)
find_package(pybind11 CONFIG REQUIRED)

pybind11_add_module(seal "${SEAL_PYTHON_SRC}/src/wrapper.cpp")
target_link_libraries(seal PRIVATE SEAL::seal)
if(MSVC)
    target_compile_options(seal PRIVATE /utf-8 /bigobj)
endif()

install(TARGETS seal LIBRARY DESTINATION ckksml_seal)
