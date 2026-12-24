#!/usr/bin/env python3
"""Observe localization, then signal the student tree once per match."""
import rclpy
from geometry_msgs.msg import PoseStamped
from dji_referee_protocol.msg import GameStatus
from std_msgs.msg import Int32


def main():
    rclpy.init()
    node = rclpy.create_node('student_controller')
    signal = node.create_publisher(Int32, 'manual_start', 10)
    sent = False
    last = None

    def position(msg):
        nonlocal last
        last = msg

    def game(msg):
        nonlocal sent
        if msg.game_progress != 4:
            sent = False
        elif not sent and last and signal.get_subscription_count():
            signal.publish(Int32(data=1))
            node.get_logger().info(f'Student ready x={last.pose.position.x:.2f}')
            sent = True

    node.create_subscription(PoseStamped,'robot_pose',position,5)
    node.create_subscription(GameStatus,'referee/common/game_status',game,5)
    rclpy.spin(node)


if __name__ == '__main__':
    main()
