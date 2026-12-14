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

"""Configure a Turtlesim pen without blocking the behavior executor."""

import math

from flexbe_core import EventState, Logger
from flexbe_core.proxy import ProxyServiceCaller

try:
    from turtlesim_msgs.srv import SetPen
except ModuleNotFoundError:
    from turtlesim.srv import SetPen


class SetPenState(EventState):
    """
    Set the pen color and width or raise the pen for travel.

    -- turtle_name  string  Turtle namespace.
    -- red          int     Red channel (0 to 255).
    -- green        int     Green channel (0 to 255).
    -- blue         int     Blue channel (0 to 255).
    -- width        int     Line width in pixels (1 to 255).
    -- enabled      bool    Draw while moving when true.
    -- timeout      float   Total discovery and response deadline in seconds.

    <= done          The simulator acknowledged the request.
    <= unavailable   The service was unavailable before the deadline.
    <= timeout       No response arrived before the deadline.
    <= failed        The service call failed.
    """

    def __init__(self, turtle_name='turtle1', red=0, green=59, blue=113, width=4, enabled=True, timeout=3.0):
        """Validate the service request before starting the behavior."""
        super().__init__(outcomes=['done', 'unavailable', 'timeout', 'failed'])
        if any(type(v) is not int or not 0 <= v <= 255 for v in (red, green, blue, width)) or not width:
            raise ValueError('Expected byte color channels and a positive byte width')
        if type(enabled) is not bool or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError('Expected a boolean enabled flag and positive finite timeout')
        self._topic = f"/{turtle_name.strip('/')}/set_pen"
        self._request = SetPen.Request(r=red, g=green, b=blue, width=width, off=int(not enabled))
        self._timeout_ns = int(timeout * 1e9)
        self._srv = None

    def on_start(self):
        """Share the service client with other pen states."""
        self._srv = ProxyServiceCaller({self._topic: SetPen}, wait_duration=0.0)

    def on_enter(self, userdata):
        """Start a new request on every entry."""
        self._deadline = self._node.get_clock().now().nanoseconds + self._timeout_ns
        self._sent = False
        self._return = None

    def execute(self, userdata):
        """Poll discovery and completion while preserving blocked outcomes."""
        if self._return is not None:
            return self._return
        try:
            if self._node.get_clock().now().nanoseconds >= self._deadline:
                self._return = 'timeout' if self._sent else 'unavailable'
            elif not self._sent:
                if self._srv.is_available(self._topic, wait_duration=0.0):
                    self._srv.call_async(self._topic, self._request, wait_duration=0.0)
                    self._sent = True
            elif self._srv.done(self._topic):
                self._return = 'done' if self._srv.result(self._topic) is not None else 'failed'
        except (AttributeError, RuntimeError, ValueError, TypeError) as exc:
            Logger.logwarn(f'Pen service {self._topic} failed: {exc}')
            self._return = 'failed'
        return self._return

    def on_stop(self):
        """Release this state's service reference."""
        if self._srv is not None:
            ProxyServiceCaller.remove_client(self._topic)
            self._srv = None
