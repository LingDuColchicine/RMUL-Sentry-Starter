cmake_minimum_required(VERSION 3.16)
project(behavior)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

## By adding -Wall and -Werror, the compiler does not ignore warnings anymore,
## enforcing cleaner code.
add_definitions(-Wall -Werror)

## Export compile commands for clangd
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

add_definitions(-DROOT_DIR=\"${CMAKE_CURRENT_SOURCE_DIR}/\")

#######################
## Find dependencies ##
#######################

find_package(ament_cmake_auto REQUIRED)
ament_auto_find_build_dependencies()

###########
## Build ##
###########

ament_auto_add_executable(behavior_server src/behavior_server.cpp)

ament_auto_add_library(behavior_action_client SHARED
  src/behavior_client.cpp
)

rclcpp_components_register_node(behavior_action_client
  PLUGIN behavior::SentryBehaviorClient
  EXECUTABLE behavior_client
)

ament_auto_add_library(is_game_status SHARED plugins/condition/is_game_status.cpp)
list(APPEND plugin_libs is_game_status)
ament_auto_add_library(is_manual_start SHARED plugins/condition/is_manual_start.cpp)
list(APPEND plugin_libs is_manual_start)
ament_auto_add_library(is_rfid_detected SHARED plugins/condition/is_rfid_detected.cpp)
list(APPEND plugin_libs is_rfid_detected)
ament_auto_add_library(is_nav2_ready SHARED plugins/condition/is_nav2_ready.cpp)
list(APPEND plugin_libs is_nav2_ready)
ament_auto_add_library(is_tf_ready SHARED plugins/condition/is_tf_ready.cpp)
list(APPEND plugin_libs is_tf_ready)
ament_auto_add_library(is_map_ready SHARED plugins/condition/is_map_ready.cpp)
list(APPEND plugin_libs is_map_ready)
ament_auto_add_library(send_nav2_goal SHARED plugins/action/send_nav2_goal.cpp)
list(APPEND plugin_libs send_nav2_goal)
ament_auto_add_library(send_nav2_through_poses SHARED plugins/action/send_nav2_through_poses.cpp)
list(APPEND plugin_libs send_nav2_through_poses)
foreach(bt_plugin ${plugin_libs})
  target_compile_definitions(${bt_plugin} PRIVATE BT_PLUGIN_EXPORT)
endforeach()
install(
  TARGETS ${plugin_libs}
  LIBRARY DESTINATION share/${PROJECT_NAME}/bt_plugins
  ARCHIVE DESTINATION share/${PROJECT_NAME}/bt_plugins
  RUNTIME DESTINATION share/${PROJECT_NAME}/bt_plugins
)

ament_auto_package(
  INSTALL_TO_SHARE
  behavior_trees
  params
  launch
)
