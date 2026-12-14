### Three Sails Demonstration

This [generated FlexBE behavior](../flexbe_turtlesim_demo_flexbe_behaviors/manifest/three_sails.xml)
draws the three sail outlines in blue using the FlexBE states in this repository.

After installation, start Turtlesim with a white background and launch FlexBE
in a second terminal. Source the workspace in both terminals first.

```bash
ros2 run turtlesim turtlesim_node --ros-args -p background_r:=255 -p background_g:=255 -p background_b:=255
```

```bash
ros2 launch flexbe_webui flexbe_full.launch.py
```

Load **Three Sails** and run at full autonomy with the default wall clock.
The behavior clears the canvas, raises the pen for each teleport and uses
`DrawPolylineState` to trace each sail. After about a minute, the turtle
parks below the sails with the pen raised.
