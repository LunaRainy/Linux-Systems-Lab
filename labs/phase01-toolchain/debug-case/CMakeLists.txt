cmake_minimum_required(VERSION 3.22)
project(phase01_debug_case LANGUAGES C)
set(CMAKE_C_STANDARD 17)
add_library(phase01_greeting SHARED greeting.c)
set_target_properties(phase01_greeting PROPERTIES LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/plugins)
add_executable(phase01_fault client.c)
target_link_libraries(phase01_fault PRIVATE phase01_greeting)
set_target_properties(phase01_fault PROPERTIES RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin
  BUILD_WITH_INSTALL_RPATH TRUE INSTALL_RPATH "$ORIGIN/../plugin")
