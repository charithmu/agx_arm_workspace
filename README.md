# agx_arm_workspace

Workspace-specific launch and configuration hub for the Piper + gripper setup.  
Owns everything that is specific to this robot cell and does not belong in a reusable upstream package.

Current scope:

- Composed Piper workspace URDF (arm + gripper + wrist camera via `agx_arm_wristcam`)
- Real-hardware MoveIt bringup with Piper-specific defaults (TCP offset, can port, etc.)
- Workspace URDF for RViz and scene-level consumers

The package does not own camera drivers. It only composes the selected camera into the robot description.

## Launch surfaces

| Launch file | Purpose |
|---|---|
| `view_workspace.launch.py` | RViz visualization of full workspace model (arm + camera) |
| `real_workspace.launch.py` | Real-hardware bringup with camera URDF and state publishers |
| `piper_gripper_moveit.launch.py` | Real-hardware MoveIt bringup for Piper + gripper (wraps `agx_arm_ctrl`) |

```bash
# Visualize full workspace model
ros2 launch agx_arm_workspace view_workspace.launch.py

# Real hardware with MoveIt (default tcp_offset = [0, 0, 0.1358, 0, 0, 0])
ros2 launch agx_arm_workspace piper_gripper_moveit.launch.py

# Override TCP offset
ros2 launch agx_arm_workspace piper_gripper_moveit.launch.py tcp_offset:="[0.0, 0.0, 0.12, 0.0, 0.0, 0.0]"
```