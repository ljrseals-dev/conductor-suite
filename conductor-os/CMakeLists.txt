cmake_minimum_required(VERSION 3.20)
project(conductor_os CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(conductor-runtime
    host/run_conductor.cpp
    kernel/pop.cpp
    kernel/sol.cpp
    kernel/loader.cpp
    kernel/runtime.cpp
    kernel/checkpoint.cpp
)
target_include_directories(conductor-runtime PRIVATE kernel)
target_compile_options(conductor-runtime PRIVATE -Wall -Wextra)
