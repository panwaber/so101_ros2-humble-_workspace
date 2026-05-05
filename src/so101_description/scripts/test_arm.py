#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration

class ArmControllerClient(Node):
    def __init__(self):
        super().__init__('arm_test_client')
        # 建立兩個 Publisher，分別對準兩個控制器
        self.arm_pub = self.create_publisher(JointTrajectory, '/arm_controller/joint_trajectory', 10)
        self.gripper_pub = self.create_publisher(JointTrajectory, '/gripper_controller/joint_trajectory', 10)

    def send_goal(self):
        # 1. 發送手臂指令 (5 個關節)
        arm_msg = JointTrajectory()
        arm_msg.joint_names = ['shoulder_pan', 'shoulder_lift', 'elbow_flex', 'wrist_flex', 'wrist_roll']
        
        arm_point = JointTrajectoryPoint()
        # 注意：這裡的數值會依照你剛才在 URDF 校正後的角度為準
        arm_point.positions = [0.0, 0.0, 0.0, 0.0, 0.0] 
        arm_point.time_from_start = Duration(sec=2, nanosec=0)
        arm_msg.points.append(arm_point)
        
        # 2. 發送夾爪指令 (1 個關節)
        gripper_msg = JointTrajectory()
        gripper_msg.joint_names = ['gripper']
        
        gripper_point = JointTrajectoryPoint()
        gripper_point.positions = [0.0] # 夾爪開合角度
        gripper_point.time_from_start = Duration(sec=1, nanosec=0)
        gripper_msg.points.append(gripper_point)

        # 正式發送
        self.arm_pub.publish(arm_msg)
        self.gripper_pub.publish(gripper_msg)
        self.get_logger().info('手臂與夾爪指令已成功發送！')

def main(args=None):
    rclpy.init(args=args)
    node = ArmControllerClient()
    
    # 這裡改成直接呼叫，不再透過 timer，確保程式執行時立刻發送
    node.send_goal()
    
    # 給系統一點時間把封包送出去
    rclpy.spin_once(node, timeout_sec=1.0) 
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()