import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    pkg_name = 'so101_description'
    urdf_file = os.path.join(get_package_share_directory(pkg_name), 'urdf', 'so101.urdf')
    
    # 讀取 URDF 檔案內容變成字串
    with open(urdf_file, 'r') as infp:
        robot_desc = infp.read()

    return LaunchDescription([
        # 1. 發布機器人狀態與 TF 座標
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_desc}]
        ),
        # 2. 彈出拉桿視窗，讓我們手動「假裝」發送馬達角度
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
        ),
        # 3. 啟動 RViz2 視覺化
        Node(
            package='rviz2',
            executable='rviz2',
        )
    ])