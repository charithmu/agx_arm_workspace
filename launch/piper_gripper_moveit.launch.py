from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
import os

from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    base_launch = os.path.join(
        get_package_share_directory("agx_arm_ctrl"),
        "launch",
        "start_single_agx_arm_moveit.launch.py",
    )

    args = [
        DeclareLaunchArgument("log_level", default_value="info"),
        DeclareLaunchArgument("namespace", default_value=""),
        DeclareLaunchArgument("can_port", default_value="can0"),
        DeclareLaunchArgument("revo2_type", default_value="left"),
        DeclareLaunchArgument("auto_enable", default_value="true"),
        DeclareLaunchArgument("fast_mode", default_value="false"),
        DeclareLaunchArgument("speed_percent", default_value="100"),
        DeclareLaunchArgument("pub_rate", default_value="200"),
        DeclareLaunchArgument("enable_timeout", default_value="5.0"),
        DeclareLaunchArgument(
            "tcp_offset",
            default_value="[0.0, 0.0, 0.1358, 0.0, 0.0, 0.0]",
            description="Nominal grasp-center TCP [x, y, z, rx, ry, rz] for Piper + AGX gripper.",
        ),
        DeclareLaunchArgument("gripper_default_effort", default_value="1.0"),
        DeclareLaunchArgument("follow", default_value="true"),
    ]

    launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(base_launch),
        launch_arguments={
            "log_level": LaunchConfiguration("log_level"),
            "namespace": LaunchConfiguration("namespace"),
            "can_port": LaunchConfiguration("can_port"),
            "arm_type": "piper",
            "effector_type": "agx_gripper",
            "revo2_type": LaunchConfiguration("revo2_type"),
            "auto_enable": LaunchConfiguration("auto_enable"),
            "fast_mode": LaunchConfiguration("fast_mode"),
            "speed_percent": LaunchConfiguration("speed_percent"),
            "pub_rate": LaunchConfiguration("pub_rate"),
            "enable_timeout": LaunchConfiguration("enable_timeout"),
            "tcp_offset": LaunchConfiguration("tcp_offset"),
            "gripper_default_effort": LaunchConfiguration("gripper_default_effort"),
            "follow": LaunchConfiguration("follow"),
        }.items(),
    )

    return LaunchDescription(args + [launch])