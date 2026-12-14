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

"""Exercise pen service and closed-loop Turtlesim motion with a controlled clock."""

import math
from types import SimpleNamespace
from unittest.mock import Mock, patch

from flexbe_core import Logger
from flexbe_turtlesim_demo_flexbe_states.draw_polyline_state import DrawPolylineState
from flexbe_turtlesim_demo_flexbe_states.set_pen_state import SetPenState

import pytest


def _drawing(points, **kwargs):
    with patch.object(Logger, 'localinfo'):
        state = DrawPolylineState(points, **kwargs)
    state._velocity_pub = Mock()
    state._pose_sub = Mock()
    state._now = Mock(return_value=0)
    state.on_enter(None)
    return state


def test_polyline_tracks_corners_and_stops():
    """Integrate the commanded twist along a closed path with in-place turns."""
    points = [(5.0, 3.0), (5.0, 1.0), (1.0, 1.0)]
    state = _drawing(points)
    x, y, theta = 1.0, 1.0, -math.pi
    for step in range(3000):
        state._now.return_value = step * 20_000_000
        state._pose_sub.get_last_msg.return_value = SimpleNamespace(x=x, y=y, theta=theta)
        index = state._index
        outcome = DrawPolylineState.execute(state, None)
        topic, cmd = state._velocity_pub.publish.call_args.args
        assert topic == '/turtle1/cmd_vel'
        if state._index != index:
            assert math.dist((x, y), points[index]) <= 0.03
            assert cmd.linear.x == cmd.angular.z == 0
        if outcome:
            break
        theta += cmd.angular.z * 0.02
        x += cmd.linear.x * math.cos(theta) * 0.02
        y += cmd.linear.x * math.sin(theta) * 0.02
    assert outcome == 'done' and state._index == 3
    assert DrawPolylineState.execute(state, None) == 'done'
    state.on_enter(None)
    assert state._index == 0
    assert DrawPolylineState.execute(state, None) is None


def test_fast_polyline_with_delayed_feedback():
    """Check the actual corner positions with 40 ms of pose latency."""
    points = [(5.2, 8.5), (5.2, 6.1), (2.9, 2.5), (1.2, 2.5)]
    state = _drawing(points, velocity=4.5, tolerance=0.015)
    x, y, theta = 1.2, 2.5, math.atan2(6, 4)
    history = []
    for step in range(750):
        history.append(SimpleNamespace(x=x, y=y, theta=theta))
        state._now.return_value = step * 20_000_000
        state._pose_sub.get_last_msg.return_value = history[max(0, step - 2)]
        index = state._index
        outcome = DrawPolylineState.execute(state, None)
        cmd = state._velocity_pub.publish.call_args.args[1]
        assert 0 <= cmd.linear.x <= 4.5
        if state._index != index:
            assert math.dist((x, y), points[index]) <= 0.015
            assert cmd.linear.x == cmd.angular.z == 0
        if outcome:
            break
        theta += cmd.angular.z * 0.02
        x += cmd.linear.x * math.cos(theta) * 0.02
        y += cmd.linear.x * math.sin(theta) * 0.02
    assert outcome == 'done' and state._index == len(points)


def test_polyline_pause_stale_pose_and_deadline():
    """Do not reuse old feedback after resuming or leave velocity active on exit."""
    state = _drawing([[1, 1]])
    state.on_pause()
    state._now.return_value = 40_000_000_000
    state.on_resume(None)
    assert DrawPolylineState.execute(state, None) is None
    state._now.return_value += 1_100_000_000
    assert DrawPolylineState.execute(state, None) == 'unavailable'
    state.on_enter(None)
    state._now.return_value += 61_000_000_000
    assert DrawPolylineState.execute(state, None) == 'timeout'
    state.on_enter(None)
    state._pose_sub.get_last_msg.return_value = SimpleNamespace(x=math.nan, y=0, theta=0)
    assert DrawPolylineState.execute(state, None) == 'failed'
    state.on_exit(None)
    cmd = state._velocity_pub.publish.call_args.args[1]
    assert cmd.linear.x == cmd.angular.z == 0.0


def test_invalid_drawing_parameters():
    """Reject empty or malformed paths and invalid color channels."""
    for points in ([], [1], [[0, math.inf]], [[1, 2, 3]]):
        with pytest.raises(ValueError):
            _drawing(points)
    with pytest.raises(ValueError):
        SetPenState(red=256)


def test_pen_request_and_reentry():
    """Check byte fields, one request per entry and both timeout cases."""
    pen = SetPenState(enabled=False, red=13, green=45, blue=88, width=5)
    pen._node = Mock()
    now = pen._node.get_clock.return_value.now.return_value
    now.nanoseconds = 0
    pen._srv = Mock()
    pen.on_enter(None)
    assert SetPenState.execute(pen, None) is None
    topic, request = pen._srv.call_async.call_args.args
    assert topic == '/turtle1/set_pen'
    assert (request.r, request.g, request.b, request.width, request.off) == (13, 45, 88, 5, 1)
    assert SetPenState.execute(pen, None) == 'done'
    assert SetPenState.execute(pen, None) == 'done'
    pen._srv.call_async.assert_called_once()
    pen.on_enter(None)
    pen._srv.is_available.return_value = False
    now.nanoseconds += 4_000_000_000
    assert SetPenState.execute(pen, None) == 'unavailable'
    pen.on_enter(None)
    pen._srv.is_available.return_value = True
    assert SetPenState.execute(pen, None) is None
    now.nanoseconds += 4_000_000_000
    assert SetPenState.execute(pen, None) == 'timeout'
    pen.on_enter(None)
    pen._srv.result.return_value = None
    assert SetPenState.execute(pen, None) is None
    assert SetPenState.execute(pen, None) == 'failed'
