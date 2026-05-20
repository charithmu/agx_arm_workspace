from __future__ import annotations

import os
import shutil
import subprocess

from ament_index_python.packages import get_package_share_directory
from agx_arm_wristcam.config_io import resolve_camera_setup
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo, OpaqueFunction
from launch.conditions import IfCondition
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def _launch_setup(context, *args, **kwargs):
    camera_setup = resolve_camera_setup(
        camera_model=LaunchConfiguration("camera_model").perform(context),
        calibration_name=LaunchConfiguration("calibration_name").perform(context),
        namespace=LaunchConfiguration("namespace").perform(context),
    )

    xacro_path = os.path.join(
        get_package_share_directory("agx_arm_workspace"),
        "urdf",
        "piper_workspace.urdf.xacro",
    )

    xacro_command = [
        PathJoinSubstitution([FindExecutable(name="xacro")]),
        " ",
        PathJoinSubstitution(
            [FindPackageShare("agx_arm_workspace"), "urdf", "piper_workspace.urdf.xacro"]
        ),
        " camera_config_file:=",
        camera_setup["camera_config_file"],
        " extrinsic_file:=",
        camera_setup["extrinsic_file"],
    ]

    robot_description = {
        "robot_description": ParameterValue(Command(xacro_command), value_type=str)
    }

    if LaunchConfiguration("dump_urdf").perform(context).lower() == "true":
        dump_path = LaunchConfiguration("dump_path").perform(context)
        os.makedirs(os.path.dirname(dump_path), exist_ok=True)
        with open(dump_path, "w", encoding="utf-8") as handle:
            subprocess.run(
                [
                    shutil.which("xacro") or "xacro",
                    xacro_path,
                    f"camera_config_file:={camera_setup['camera_config_file']}",
                    f"extrinsic_file:={camera_setup['extrinsic_file']}",
                ],
                check=True,
                text=True,
                stdout=handle,
            )

    rviz_config = os.path.join(
        get_package_share_directory("agx_arm_description"),
        "rviz",
        "display.rviz",
    )
    gui_enabled = LaunchConfiguration("gui").perform(context).lower() == "true"

    return [
        LogInfo(
            msg=(
                "Workspace description using "
                f"camera={camera_setup['camera_model']} "
                f"calibration={camera_setup['calibration_name']}"
            )
        ),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            output="screen",
            parameters=[
                robot_description,
                {"use_sim_time": LaunchConfiguration("use_sim_time")},
            ],
        ),
        Node(
            package="joint_state_publisher_gui" if gui_enabled else "joint_state_publisher",
            executable="joint_state_publisher_gui" if gui_enabled else "joint_state_publisher",
            output="screen",
            parameters=[{"use_sim_time": LaunchConfiguration("use_sim_time")}],
        ),
        Node(
            package="rviz2",
            executable="rviz2",
            output="log",
            arguments=["-d", rviz_config],
            parameters=[{"use_sim_time": LaunchConfiguration("use_sim_time")}],
            condition=IfCondition(LaunchConfiguration("use_rviz")),
        ),
    ]


def generate_launch_description():
    return LaunchDescription(
        [
            DeclareLaunchArgument("camera_model", default_value="", description="Optional camera override."),
            DeclareLaunchArgument(
                "calibration_name",
                default_value="",
                description="Optional calibration profile override.",
            ),
            DeclareLaunchArgument("namespace", default_value="", description="Optional camera namespace override."),
            DeclareLaunchArgument("gui", default_value="true", description="Use joint_state_publisher_gui."),
            DeclareLaunchArgument("use_rviz", default_value="true", description="Launch RViz."),
            DeclareLaunchArgument("use_sim_time", default_value="false", description="Use sim time."),
            DeclareLaunchArgument("dump_urdf", default_value="false", description="Write the expanded URDF to disk."),
            DeclareLaunchArgument(
                "dump_path",
                default_value="/tmp/agx_workspace_generated.urdf",
                description="Path written when dump_urdf is true.",
            ),
            OpaqueFunction(function=_launch_setup),
        ]
    )