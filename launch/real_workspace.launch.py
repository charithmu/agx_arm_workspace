from __future__ import annotations

import os
import shutil
import subprocess

from ament_index_python.packages import get_package_share_directory
from agx_arm_wristcam.config_io import resolve_camera_setup
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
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

    robot_description = {
        "robot_description": ParameterValue(
            Command(
                [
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
            ),
            value_type=str,
        )
    }

    actions = [
        LogInfo(
            msg=(
                "Real workspace view using "
                f"camera={camera_setup['camera_model']} "
                f"calibration={camera_setup['calibration_name']}"
            )
        ),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            output="screen",
            parameters=[robot_description],
        ),
        Node(
            package="rviz2",
            executable="rviz2",
            output="log",
            arguments=[
                "-d",
                os.path.join(get_package_share_directory("agx_arm_description"), "rviz", "display.rviz"),
            ],
            condition=IfCondition(LaunchConfiguration("use_rviz")),
        ),
    ]

    if LaunchConfiguration("start_camera").perform(context).lower() == "true":
        eyes_share = get_package_share_directory("agx_arm_wristcam")
        actions.append(
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(os.path.join(eyes_share, "launch", "bringup.launch.py")),
                launch_arguments={
                    "camera_model": camera_setup["camera_model"],
                    "calibration_name": camera_setup["calibration_name"],
                    "namespace": camera_setup["namespace"],
                    "start_driver": "true",
                }.items(),
            )
        )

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

    return actions


def generate_launch_description():
    return LaunchDescription(
        [
            DeclareLaunchArgument("camera_model", default_value="", description="Optional camera override."),
            DeclareLaunchArgument("calibration_name", default_value="", description="Optional calibration override."),
            DeclareLaunchArgument("namespace", default_value="", description="Optional camera namespace override."),
            DeclareLaunchArgument("start_camera", default_value="true", description="Launch the camera driver wrapper."),
            DeclareLaunchArgument("use_rviz", default_value="true", description="Launch RViz."),
            DeclareLaunchArgument("dump_urdf", default_value="false", description="Write the expanded URDF to disk."),
            DeclareLaunchArgument(
                "dump_path",
                default_value="/tmp/agx_workspace_generated_real.urdf",
                description="Path written when dump_urdf is true.",
            ),
            OpaqueFunction(function=_launch_setup),
        ]
    )