#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from moveit_msgs.msg import CollisionObject
from shape_msgs.msg import SolidPrimitive
from geometry_msgs.msg import Pose

class SceneManager(Node):
    def __init__(self):
        super().__init__('scene_manager_node')
        # 建立一個 Publisher，專門對 MoveIt 的碰撞物件頻道發送訊息
        self.publisher_ = self.create_publisher(CollisionObject, '/collision_object', 10)
        # 等待一下，確保 Publisher 已經連上 ROS 網路
        self.get_logger().info('場景管理器已啟動，準備加入目標物...')

    def add_target_box(self, box_id, x, y, z):
        box = CollisionObject()
        box.id = box_id
        box.header.frame_id = "world"  # 對齊你 URDF 裡的中心點

        # 定義形狀：長方體 (BOX)
        primitive = SolidPrimitive()
        primitive.type = SolidPrimitive.BOX
        primitive.dimensions = [0.05, 0.05, 0.05]  # 長寬高都是 5 公分

        # 定義位置與姿態
        pose = Pose()
        pose.position.x = float(x)
        pose.position.y = float(y)
        pose.position.z = float(z)
        pose.orientation.w = 1.0  # 四元數，1.0 代表不旋轉

        # 將形狀與位置塞入物件中
        box.primitives.append(primitive)
        box.primitive_poses.append(pose)
        
        # 告訴 MoveIt 這是要「新增 (ADD)」的操作
        box.operation = CollisionObject.ADD

        # 發送！
        self.publisher_.publish(box)
        self.get_logger().info(f'已在座標 ({x}, {y}, {z}) 加入目標物: {box_id}')

def main(args=None):
    rclpy.init(args=args)
    scene_manager = SceneManager()

    # 給系統一點點時間建立通訊
    import time
    time.sleep(1.0) 

    # 執行新增方塊的動作：放在 x=0.15, y=0.0 (兩隻手臂中間前面一點)
    scene_manager.add_target_box("target_box_A", 0.15, 0.0, 0.025)

    # 為了確保訊息發送完成，讓 Node 跑一下下再關閉
    rclpy.spin_once(scene_manager, timeout_sec=1.0)
    
    scene_manager.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()