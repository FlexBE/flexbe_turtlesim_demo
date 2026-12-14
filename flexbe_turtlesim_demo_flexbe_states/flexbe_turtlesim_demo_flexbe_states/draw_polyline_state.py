#!/usr/bin/env python3

# Copyright 2026 Christopher Newport University
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Trace a sequence of Turtlesim waypoints using pose feedback."""

import math

from flexbe_core import EventState
from flexbe_core.proxy import ProxyPublisher, ProxySubscriberCached

from geometry_msgs.msg import Twist

try:
    from turtlesim_msgs.msg import Pose
except ModuleNotFoundError:
    from turtlesim.msg import Pose


class DrawPolylineState(EventState):
    """
    Turn and drive from the current pose through absolute waypoints in order.

    -- waypoints    list    Nonempty list of [x, y] targets in Turtlesim units.
    -- turtle_name  string  Turtle namespace.
    -- velocity     float   Maximum forward speed in units per second.
    -- tolerance    float   Arrival radius in Turtlesim units.
    -- timeout      float   Total active drawing time allowed in seconds.
    -- pose_timeout float   Maximum age of pose feedback in seconds.

    <= done          Reached every waypoint within tolerance.
    <= unavailable   Pose feedback was missing or stopped.
    <= timeout       The drawing deadline expired.
    <= failed        The simulator supplied a nonfinite pose.
    """

    def __init__(self, waypoints, turtle_name='turtle1', velocity=1.5, tolerance=0.03, timeout=60.0, pose_timeout=1.0):
        """Validate the path and controller limits."""
        super().__init__(desired_rate=50, outcomes=['done', 'unavailable', 'timeout', 'failed'])
        if not isinstance(waypoints, (list, tuple)) or not waypoints:
            raise ValueError('Provide at least one waypoint')
        if any(not isinstance(p, (list, tuple)) or len(p) != 2 or
               not all(isinstance(v, (int, float)) and math.isfinite(v) for v in p) for p in waypoints):
            raise ValueError('Expected finite [x, y] waypoint pairs')
        if not all(math.isfinite(v) and v > 0 for v in (velocity, tolerance, timeout, pose_timeout)):
            raise ValueError('Speed, tolerance and time limits must be positive and finite')
        self._points = tuple((float(x), float(y)) for x, y in waypoints)
        self._velocity = float(velocity)
        self._tolerance = tolerance
        self._timeout_ns = int(timeout * 1e9)
        self._pose_timeout_ns = int(pose_timeout * 1e9)
        prefix = '/' + turtle_name.strip('/')
        self._cmd_topic = prefix + '/cmd_vel'
        self._pose_topic = prefix + '/pose'
        self._velocity_pub = None
        self._pose_sub = None

    def on_start(self):
        """Acquire shared velocity and pose proxies."""
        self._velocity_pub = ProxyPublisher({self._cmd_topic: Twist})
        self._pose_sub = ProxySubscriberCached({self._pose_topic: Pose}, inst_id=id(self))

    def _now(self):
        return self._node.get_clock().now().nanoseconds

    def on_enter(self, userdata):
        """Wait for fresh feedback, ignoring the pose cached before teleporting."""
        self._index = 0
        self._return = None
        self._last_update = self._now()
        self._deadline = self._last_update + self._timeout_ns
        self._last_pose = self._pose_sub.get_last_msg(self._pose_topic)
        self._stop()

    def _stop(self):
        if self._velocity_pub is not None:
            self._velocity_pub.publish(self._cmd_topic, Twist())

    def _finish(self, outcome):
        self._stop()
        self._return = outcome
        return outcome

    def execute(self, userdata):
        """Use wrapped heading error and slow down near each corner."""
        if self._return is not None:
            return self._return
        now = self._now()
        if now >= self._deadline:
            return self._finish('timeout')
        pose = self._pose_sub.get_last_msg(self._pose_topic)
        if pose is None or pose is self._last_pose:
            if now - self._last_update >= self._pose_timeout_ns:
                return self._finish('unavailable')
            return None
        self._last_pose = pose
        self._last_update = now
        if not all(math.isfinite(v) for v in (pose.x, pose.y, pose.theta)):
            return self._finish('failed')

        x, y = self._points[self._index]
        dx, dy = x - pose.x, y - pose.y
        distance = math.hypot(dx, dy)
        if distance <= self._tolerance:
            self._index += 1
            if self._index == len(self._points):
                return self._finish('done')
            self._stop()
            return None

        error = math.remainder(math.atan2(dy, dx) - pose.theta, math.tau)
        cmd = Twist()
        cmd.angular.z = max(-3.0, min(3.0, 5.0 * error))
        if abs(error) < 0.025:
            # At 50 Hz, close at most 7% of the remaining gap per nominal tick.
            # Stop at the waypoint before turning toward the next segment.
            cmd.linear.x = min(self._velocity, 3.5 * distance)
        self._velocity_pub.publish(self._cmd_topic, cmd)
        return None

    def on_pause(self):
        """Stop while paused."""
        self._paused_at = self._now()
        self._stop()

    def on_resume(self, userdata):
        """Exclude paused time and wait for a fresh pose."""
        self._last_update = self._now()
        self._deadline += self._last_update - self._paused_at
        self._last_pose = self._pose_sub.get_last_msg(self._pose_topic)

    def on_exit(self, userdata):
        """Stop even when a transition interrupts drawing."""
        self._stop()

    def on_stop(self):
        """Stop motion and release the shared proxies."""
        self._stop()
        if self._velocity_pub is not None:
            ProxyPublisher.remove_publisher(self._cmd_topic)
            self._velocity_pub = None
        if self._pose_sub is not None:
            self._pose_sub.unsubscribe_topic(self._pose_topic, inst_id=id(self))
            self._pose_sub = None
