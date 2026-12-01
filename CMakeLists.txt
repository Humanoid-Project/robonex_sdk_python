cmake_minimum_required(VERSION 3.16)
project(robonex_sdk_python LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(ROBONEX_SDK_CPP_TAG "v3.3.0")
set(ROBONEX_SDK_CPP_COMMIT "316793ef6c7e3582524aa56c7c5332cef3f8d185")
set(ROBONEX_SDK_SOURCE_DIR "" CACHE PATH "Local robonex_sdk (C++) checkout; empty fetches ${ROBONEX_SDK_CPP_COMMIT} from GitHub")
if(NOT ROBONEX_SDK_SOURCE_DIR AND DEFINED ENV{ROBONEX_SDK_SOURCE_DIR})
  set(ROBONEX_SDK_SOURCE_DIR "$ENV{ROBONEX_SDK_SOURCE_DIR}")
endif()
if(NOT ROBONEX_SDK_SOURCE_DIR)
  include(FetchContent)
  FetchContent_Declare(robonex_sdk_cpp
    GIT_REPOSITORY https://github.com/Humanoid-Project/robonex_sdk.git
    GIT_TAG ${ROBONEX_SDK_CPP_COMMIT})
  FetchContent_GetProperties(robonex_sdk_cpp)
  if(NOT robonex_sdk_cpp_POPULATED)
    FetchContent_Populate(robonex_sdk_cpp)
  endif()
  set(ROBONEX_SDK_SOURCE_DIR "${robonex_sdk_cpp_SOURCE_DIR}")
endif()
set(N100_DIR "${ROBONEX_SDK_SOURCE_DIR}/src/sensors/n100")
if(NOT EXISTS "${N100_DIR}/imu_driver.cpp")
  message(FATAL_ERROR "robonex_sdk N100 driver not found in ${ROBONEX_SDK_SOURCE_DIR}")
endif()

find_package(Threads REQUIRED)
add_library(robonex_n100 STATIC
  ${N100_DIR}/crc.cpp
  ${N100_DIR}/serial_port.cpp
  ${N100_DIR}/imu_driver.cpp)
target_include_directories(robonex_n100 PUBLIC ${ROBONEX_SDK_SOURCE_DIR}/include)
target_link_libraries(robonex_n100 PUBLIC Threads::Threads)
target_compile_options(robonex_n100 PRIVATE -ffp-contract=off)
set_target_properties(robonex_n100 PROPERTIES POSITION_INDEPENDENT_CODE ON)

find_package(Python 3.10 COMPONENTS Interpreter Development.Module REQUIRED)
find_package(pybind11 CONFIG REQUIRED)
pybind11_add_module(n100 MODULE src/n100_binding.cpp)
target_link_libraries(n100 PRIVATE robonex_n100)
target_compile_options(n100 PRIVATE -Wall -Wextra -Wpedantic -ffp-contract=off)
install(TARGETS n100 LIBRARY DESTINATION robonex_sdk_py/sensors)
