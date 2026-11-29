cmake_minimum_required(VERSION 3.22)
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
  project(lab04 LANGUAGES C)
endif()
include(${CMAKE_CURRENT_LIST_DIR}/../../../cmake/Lab.cmake)
lsl_add_lab(04)
add_library(lab04_math_static STATIC lib/scale.c)
add_library(lab04_math_shared SHARED lib/scale.c)
foreach(library IN ITEMS lab04_math_static lab04_math_shared)
  target_include_directories(${library} PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)
  set_target_properties(${library} PROPERTIES OUTPUT_NAME lab04_math
    C_STANDARD 17 C_STANDARD_REQUIRED YES C_EXTENSIONS NO
    ARCHIVE_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib
    LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)
endforeach()
target_link_libraries(lab04 PRIVATE lab04_math_static)
add_executable(lab04_shared src/main.c)
target_link_libraries(lab04_shared PRIVATE lab04_math_shared)
add_dependencies(lab04 lab04_shared)
set_target_properties(lab04_shared PROPERTIES BUILD_WITH_INSTALL_RPATH TRUE
  C_STANDARD 17 C_STANDARD_REQUIRED YES C_EXTENSIONS NO
  RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin
  INSTALL_RPATH "$ORIGIN/../lib")
