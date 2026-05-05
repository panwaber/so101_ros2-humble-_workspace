import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    pkg_name = 'so101_description'
    urdf_file = os.path.join(get_package_share_directory(pkg_name), 'urdf', 'so101.urdf')
    config_file = os.path.join(get_package_share_directory(pkg_name), 'config', 'ros2_controllers.yaml')
    
    with open(urdf_file, 'r') as infp:
        robot_desc = infp.read()

    return LaunchDescription([
        # 1. 狀態發布器
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_desc}]
        ),
        # 2. 控制中樞 (Controller Manager)
        Node(
            package='controller_manager',
            executable='ros2_control_node',
            parameters=[{'robot_description': robot_desc}, config_file],
            output='screen'
        ),
        # 3. 載入並啟動 Broadcaster (改用 spawner，它會自動等待 manager 準備好)
        Node(
            package="controller_manager",
            executable="spawner",
            arguments=["joint_state_broadcaster"],
        ),
        # 4. 載入並啟動 Arm Controller
        Node(
            package="controller_manager",
            executable="spawner",
            arguments=["arm_controller"],
        ),
        # 5. RViz2
        Node(package='rviz2', executable='rviz2')
    ])