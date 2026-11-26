cmake_minimum_required(VERSION 3.16)
project(aegis_plugin_voltage_check LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(voltage_check main.cpp)

# MinGW 下静态链接运行库，插件单文件即可分发（无需目标机安装 MinGW DLL）。
if(MINGW)
    target_link_options(voltage_check PRIVATE -static)
endif()
