#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, PositionConstraint, BoundingVolume
from shape_msgs.msg import SolidPrimitive
from geometry_msgs.msg import Pose

class MoveArmXYZNode(Node):
    def __init__(self):
        super().__init__('move_arm_xyz_node')
        self._action_client = ActionClient(self, MoveGroup, 'move_action')

    def send_goal(self, target_x, target_y, target_z):
        self.get_logger().info('等待 MoveGroup Action Server...')
        self._action_client.wait_for_server()

        goal_msg = MoveGroup.Goal()
        goal_msg.request.group_name = 'arm1'
        goal_msg.request.num_planning_attempts = 10
        goal_msg.request.allowed_planning_time = 5.0
        goal_msg.request.max_velocity_scaling_factor = 0.5
        goal_msg.request.max_acceleration_scaling_factor = 0.5

        # 建立位置約束 (Position Constraint)
        target_pose = Pose()
        target_pose.position.x = float(target_x)
        target_pose.position.y = float(target_y)
        target_pose.position.z = float(target_z)
        # 註：因為開啟了 position_only_ik，引擎會自動忽略手腕的旋轉要求

        pos_constraint = PositionConstraint()
        pos_constraint.header.frame_id = "world"
        pos_constraint.link_name = "arm1_gripper_link" # 指定末端連桿

        # 建立一個 2 公分的「容許誤差球體」
        bv = BoundingVolume()
        sphere = SolidPrimitive()
        sphere.type = SolidPrimitive.SPHERE
        sphere.dimensions = [0.02] 
        bv.primitives.append(sphere)
        bv.primitive_poses.append(target_pose)
        
        pos_constraint.constraint_region = bv
        pos_constraint.weight = 1.0

        goal_msg.request.goal_constraints.append(Constraints())
        goal_msg.request.goal_constraints[0].position_constraints.append(pos_constraint)

        self.get_logger().info(f'發送目標座標: X={target_x}, Y={target_y}, Z={target_z} ...')
        self._send_goal_future = self._action_client.send_goal_async(goal_msg)
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('目標被拒絕！(可能超出物理極限或會發生碰撞)')
            return

        self.get_logger().info('目標已接受，開始計算路徑並移動...')
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        result = future.result().result
        if result.error_code.val == 1:
            self.get_logger().info('🎉 成功抵達目標 XYZ 座標！')
        else:
            self.get_logger().error(f'動作失敗，錯誤代碼: {result.error_code.val}')
        rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)
    node = MoveArmXYZNode()
    
    # 測試一個安全的空間座標：往前 15cm，往左 20cm，高度 15cm
    node.send_goal(0.15, 0.0, 0.15)
    
    rclpy.spin(node)

if __name__ == '__main__':
    main()