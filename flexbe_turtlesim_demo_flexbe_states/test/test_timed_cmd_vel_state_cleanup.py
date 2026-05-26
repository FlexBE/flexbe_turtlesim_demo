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

"""Regression tests for TimedCmdVelState cleanup hooks."""

from types import SimpleNamespace
import unittest
from unittest.mock import patch

from flexbe_turtlesim_demo_flexbe_states.timed_cmd_vel_state import TimedCmdVelState

from geometry_msgs.msg import Twist


class _FakePublisher:

    def __init__(self):
        self.messages = []

    def publish(self, topic, msg):
        self.messages.append((topic, msg))


class _FakeTime:

    def __init__(self, nanoseconds):
        self.nanoseconds = nanoseconds


class _FakeClock:

    def __init__(self):
        self._now = _FakeTime(0)

    def now(self):
        return self._now


class _FakeNode:

    def __init__(self):
        self._clock = _FakeClock()

    def get_clock(self):
        return self._clock


class TestTimedCmdVelStateCleanup(unittest.TestCase):
    """Ensure open-loop velocity commands are cleared on interruption paths."""

    def _make_state(self):
        state = object.__new__(TimedCmdVelState)
        state._cmd_topic = '/turtle1/cmd_vel'
        state._publisher = _FakePublisher()
        state._stop_twist = Twist()
        state._twist = Twist()
        state._node = _FakeNode()
        state._target_time = type('TargetTime', (), {'nanoseconds': int(1e9)})()
        state._start_time = None
        state._pause_time = None
        state._paused_duration_ns = 0
        state._return = None
        state._name = 'TimedCmdVelState'
        return state

    def test_on_pause_and_on_stop_publish_zero_twist(self):
        """Pause and stop should both actively clear the last commanded velocity."""
        state = self._make_state()

        state.on_pause()
        state.on_stop()

        self.assertEqual(2, len(state._publisher.messages))
        for topic, msg in state._publisher.messages:
            self.assertEqual('/turtle1/cmd_vel', topic)
            self.assertEqual(0.0, msg.linear.x)
            self.assertEqual(0.0, msg.angular.z)

    def test_on_exit_stops_only_when_interrupted(self):
        """Normal chained completion should not publish a stop, but interruption should."""
        interrupted_state = self._make_state()
        interrupted_state._return = None

        interrupted_state.on_exit(SimpleNamespace())

        self.assertEqual(1, len(interrupted_state._publisher.messages))
        topic, msg = interrupted_state._publisher.messages[0]
        self.assertEqual('/turtle1/cmd_vel', topic)
        self.assertEqual(0.0, msg.linear.x)
        self.assertEqual(0.0, msg.angular.z)

        completed_state = self._make_state()
        completed_state._return = 'done'

        completed_state.on_exit(SimpleNamespace())

        self.assertEqual([], completed_state._publisher.messages)

    @patch('flexbe_turtlesim_demo_flexbe_states.timed_cmd_vel_state.Logger.localinfo_throttle')
    @patch('flexbe_turtlesim_demo_flexbe_states.timed_cmd_vel_state.Logger.localinfo')
    def test_on_resume_excludes_paused_time_from_completion(self, _localinfo, _localinfo_throttle):
        """A long pause should not cause the state to complete immediately on resume."""
        state = self._make_state()
        clock = state._node.get_clock()

        clock._now = _FakeTime(0)
        state.on_enter(SimpleNamespace())

        clock._now = _FakeTime(400_000_000)
        state.on_pause()

        clock._now = _FakeTime(2_400_000_000)
        state.on_resume(SimpleNamespace())

        clock._now = _FakeTime(2_500_000_000)
        self.assertIsNone(state.execute(SimpleNamespace()))

        clock._now = _FakeTime(3_100_000_000)
        self.assertEqual('done', state.execute(SimpleNamespace()))


if __name__ == '__main__':
    unittest.main()
