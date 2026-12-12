cmake_minimum_required(VERSION 3.20)
project(lljyd_host_smoke LANGUAGES C CXX)
add_executable(host_smoke main.cpp add.c)
target_compile_features(host_smoke PRIVATE cxx_std_17)
