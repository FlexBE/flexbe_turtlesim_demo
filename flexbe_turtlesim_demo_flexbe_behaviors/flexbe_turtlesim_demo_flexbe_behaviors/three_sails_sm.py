#!/usr/bin/env python3
# -*- coding: utf-8 -*-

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

###########################################################
#               WARNING: Generated code!                  #
#              **************************                 #
# Manual changes may get lost if file is generated again. #
# Only code inside the [MANUAL] tags will be kept.        #
###########################################################

"""
Define Three Sails.

Draw the three sail outlines and return home with the pen raised.

Created on December 2026
@author: Christopher Newport University
"""


from flexbe_core import Autonomy
from flexbe_core import Behavior
from flexbe_core import ConcurrencyContainer
from flexbe_core import Logger
from flexbe_core import OperatableStateMachine
from flexbe_core import PriorityContainer
from flexbe_core import initialize_flexbe_core
from flexbe_turtlesim_demo_flexbe_states.clear_turtlesim_state import ClearTurtlesimState
from flexbe_turtlesim_demo_flexbe_states.draw_polyline_state import DrawPolylineState
from flexbe_turtlesim_demo_flexbe_states.set_pen_state import SetPenState
from flexbe_turtlesim_demo_flexbe_states.teleport_absolute_state import TeleportAbsoluteState

# Additional imports can be added inside the following tags
# [MANUAL_IMPORT]


# [/MANUAL_IMPORT]


class ThreeSailsSM(Behavior):
    """
    Define Three Sails.

    Draw the three sail outlines and return home with the pen raised.
    """

    def __init__(self, node):
        super().__init__()
        self.name = 'Three Sails'

        # parameters of this behavior

        # Initialize ROS node information
        initialize_flexbe_core(node)

        # references to used behaviors

        # Additional initialization code can be added inside the following tags
        # [MANUAL_INIT]


        # [/MANUAL_INIT]

        # Behavior comments:

    def create(self):
        """Create state machine."""
        # Root state machine
        # finished:x:326 y:286, failed:x:326 y:60
        _state_machine = OperatableStateMachine(outcomes=['finished', 'failed'])
        _state_machine.userdata.sail0_pose = [5.8, 2.5, 0.0]
        _state_machine.userdata.sail1_pose = [3.5, 2.5, 0.0]
        _state_machine.userdata.sail2_pose = [1.2, 2.5, 0.0]
        _state_machine.userdata.home_pose = [5.5, 1.5, 0.0]

        # Additional creation code can be added inside the following tags
        # [MANUAL_CREATE]


        # [/MANUAL_CREATE]

        # finished:x:1082 y:1184, failed:x:1082 y:665
        _sm_threesails_0 = OperatableStateMachine(outcomes=['finished', 'failed'],
                                                  input_keys=['sail0_pose', 'sail1_pose', 'sail2_pose', 'home_pose'])

        with _sm_threesails_0:
            # x:80 y:60
            OperatableStateMachine.add('0_pen_up',
                                       SetPenState(turtle_name='turtle1',
                                                   red=0,
                                                   green=59,
                                                   blue=113,
                                                   width=4,
                                                   enabled=False,
                                                   timeout=3.0),
                                       transitions={'done': '2_clear_canvas'  # 316 83 283 78 414 87
                                                    , 'unavailable': 'failed'  # 1014 282 283 109 1081 663
                                                    , 'timeout': 'failed'  # 1014 282 283 109 1081 663
                                                    , 'failed': 'failed'  # 1014 282 283 109 1081 663
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:414 y:274
            OperatableStateMachine.add('11_draw_sail2',
                                       DrawPolylineState(waypoints=[[5.2, 8.5],
                                                                    [5.2, 6.1],
                                                                    [2.9, 2.5],
                                                                    [1.2, 2.5]],
                                                         turtle_name='turtle1',
                                                         velocity=3.0,
                                                         tolerance=0.03,
                                                         timeout=60.0,
                                                         pose_timeout=1.0),
                                       transitions={'done': '14_pen_up'  # 381 297 414 292 283 301
                                                    , 'unavailable': '13_abort_pen_up'  # 398 407 491 329 283 413
                                                    , 'timeout': '13_abort_pen_up'  # 398 407 491 329 283 413
                                                    , 'failed': '13_abort_pen_up'  # 398 407 491 329 283 413
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:80 y:408
            OperatableStateMachine.add('13_abort_pen_up',
                                       SetPenState(turtle_name='turtle1',
                                                   red=0,
                                                   green=59,
                                                   blue=113,
                                                   width=4,
                                                   enabled=False,
                                                   timeout=3.0),
                                       transitions={'done': 'failed'  # 733 522 283 457 1077 675
                                                    , 'unavailable': 'failed'  # 733 522 283 457 1077 675
                                                    , 'timeout': 'failed'  # 733 522 283 457 1077 675
                                                    , 'failed': 'failed'  # 733 522 283 457 1077 675
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:80 y:274
            OperatableStateMachine.add('14_pen_up',
                                       SetPenState(turtle_name='turtle1',
                                                   red=0,
                                                   green=59,
                                                   blue=113,
                                                   width=4,
                                                   enabled=False,
                                                   timeout=3.0),
                                       transitions={'done': '18_goto_sail1'  # 36 475 80 321 80 629
                                                    , 'unavailable': 'failed'  # 960 393 182 328 1077 666
                                                    , 'timeout': 'failed'  # 960 393 182 328 1077 666
                                                    , 'failed': 'failed'  # 960 393 182 328 1077 666
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:80 y:622
            OperatableStateMachine.add('18_goto_sail1',
                                       TeleportAbsoluteState(turtle_name='turtle1',
                                                             x=3.5,
                                                             y=2.5,
                                                             theta=0.0,
                                                             call_timeout=3.0,
                                                             wait_timeout=3.0,
                                                             service_name='teleport_absolute'),
                                       transitions={'done': '22_pen_blue'  # 316 645 283 640 414 649
                                                    , 'failed': 'failed'  # 670 703 283 671 1077 679
                                                    , 'call_timeout': 'failed'  # 670 703 283 671 1077 679
                                                    , 'unavailable': 'failed'  # 670 703 283 671 1077 679
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'failed': Autonomy.Low,
                                                 'call_timeout': Autonomy.Low,
                                                 'unavailable': Autonomy.Low},
                                       remapping={'pose': 'sail1_pose'})

            # x:414 y:622
            OperatableStateMachine.add('22_pen_blue',
                                       SetPenState(turtle_name='turtle1',
                                                   red=0,
                                                   green=59,
                                                   blue=113,
                                                   width=4,
                                                   enabled=True,
                                                   timeout=3.0),
                                       transitions={'done': '25_draw_sail1'  # 650 645 617 640 748 649
                                                    , 'unavailable': 'failed'  # 905 558 516 622 1077 673
                                                    , 'timeout': 'failed'  # 905 558 516 622 1077 673
                                                    , 'failed': 'failed'  # 905 558 516 622 1077 673
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:748 y:622
            OperatableStateMachine.add('25_draw_sail1',
                                       DrawPolylineState(waypoints=[[7.5, 8.5],
                                                                    [7.5, 6.1],
                                                                    [5.2, 2.5],
                                                                    [3.5, 2.5]],
                                                         turtle_name='turtle1',
                                                         velocity=3.0,
                                                         tolerance=0.03,
                                                         timeout=60.0,
                                                         pose_timeout=1.0),
                                       transitions={'done': '28_pen_up'  # 867 716 884 676 850 836
                                                    , 'unavailable': '27_abort_pen_up'  # 996 823 951 671 890 970
                                                    , 'timeout': '27_abort_pen_up'  # 996 823 951 671 890 970
                                                    , 'failed': '27_abort_pen_up'  # 996 823 951 671 890 970
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:748 y:970
            OperatableStateMachine.add('27_abort_pen_up',
                                       SetPenState(turtle_name='turtle1',
                                                   red=0,
                                                   green=59,
                                                   blue=113,
                                                   width=4,
                                                   enabled=False,
                                                   timeout=3.0),
                                       transitions={'done': 'failed'  # 1014 918 951 975 1085 696
                                                    , 'unavailable': 'failed'  # 1014 918 951 975 1085 696
                                                    , 'timeout': 'failed'  # 1014 918 951 975 1085 696
                                                    , 'failed': 'failed'  # 1014 918 951 975 1085 696
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:748 y:836
            OperatableStateMachine.add('28_pen_up',
                                       SetPenState(turtle_name='turtle1',
                                                   red=0,
                                                   green=59,
                                                   blue=113,
                                                   width=4,
                                                   enabled=False,
                                                   timeout=3.0),
                                       transitions={'done': '32_goto_sail0'  # 715 863 748 863 617 863
                                                    , 'unavailable': 'failed'  # 1015 750 951 841 1081 696
                                                    , 'timeout': 'failed'  # 1015 750 951 841 1081 696
                                                    , 'failed': 'failed'  # 1015 750 951 841 1081 696
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:414 y:60
            OperatableStateMachine.add('2_clear_canvas',
                                       ClearTurtlesimState(service_name='/clear',
                                                           wait_timeout=3.0),
                                       transitions={'done': '5_goto_sail2'  # 650 83 617 78 748 87
                                                    , 'failed': 'failed'  # 1137 357 617 107 1113 663
                                                    , 'unavailable': 'failed'  # 1137 357 617 107 1113 663
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'failed': Autonomy.Low,
                                                 'unavailable': Autonomy.Low})

            # x:414 y:836
            OperatableStateMachine.add('32_goto_sail0',
                                       TeleportAbsoluteState(turtle_name='turtle1',
                                                             x=5.8,
                                                             y=2.5,
                                                             theta=0.0,
                                                             call_timeout=3.0,
                                                             wait_timeout=3.0,
                                                             service_name='teleport_absolute'),
                                       transitions={'done': '36_pen_blue'  # 381 863 414 863 283 863
                                                    , 'failed': 'failed'  # 905 772 617 841 1077 692
                                                    , 'call_timeout': 'failed'  # 905 772 617 841 1077 692
                                                    , 'unavailable': 'failed'  # 905 772 617 841 1077 692
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'failed': Autonomy.Low,
                                                 'call_timeout': Autonomy.Low,
                                                 'unavailable': Autonomy.Low},
                                       remapping={'pose': 'sail0_pose'})

            # x:80 y:836
            OperatableStateMachine.add('36_pen_blue',
                                       SetPenState(turtle_name='turtle1',
                                                   red=0,
                                                   green=59,
                                                   blue=113,
                                                   width=4,
                                                   enabled=True,
                                                   timeout=3.0),
                                       transitions={'done': '39_draw_sail0'  # 182 997 182 890 182 1184
                                                    , 'unavailable': 'failed'  # 782 758 283 841 1077 686
                                                    , 'timeout': 'failed'  # 782 758 283 841 1077 686
                                                    , 'failed': 'failed'  # 782 758 283 841 1077 686
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:80 y:1184
            OperatableStateMachine.add('39_draw_sail0',
                                       DrawPolylineState(waypoints=[[9.8, 8.5],
                                                                    [9.8, 2.5],
                                                                    [5.8, 2.5]],
                                                         turtle_name='turtle1',
                                                         velocity=3.0,
                                                         tolerance=0.03,
                                                         timeout=60.0,
                                                         pose_timeout=1.0),
                                       transitions={'done': '42_pen_up'  # 316 1207 283 1202 414 1211
                                                    , 'unavailable': '41_abort_pen_up'  # 316 1283 283 1220 414 1345
                                                    , 'timeout': '41_abort_pen_up'  # 316 1283 283 1220 414 1345
                                                    , 'failed': '41_abort_pen_up'  # 316 1283 283 1220 414 1345
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:414 y:1318
            OperatableStateMachine.add('41_abort_pen_up',
                                       SetPenState(turtle_name='turtle1',
                                                   red=0,
                                                   green=59,
                                                   blue=113,
                                                   width=4,
                                                   enabled=False,
                                                   timeout=3.0),
                                       transitions={'done': 'failed'  # 1697 1056 617 1325 1117 670
                                                    , 'unavailable': 'failed'  # 1697 1056 617 1325 1117 670
                                                    , 'timeout': 'failed'  # 1697 1056 617 1325 1117 670
                                                    , 'failed': 'failed'  # 1697 1056 617 1325 1117 670
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:414 y:1184
            OperatableStateMachine.add('42_pen_up',
                                       SetPenState(turtle_name='turtle1',
                                                   red=0,
                                                   green=59,
                                                   blue=113,
                                                   width=4,
                                                   enabled=False,
                                                   timeout=3.0),
                                       transitions={'done': '46_go_home'  # 650 1216 617 1220 748 1211
                                                    , 'unavailable': 'failed'  # 1180 945 516 1184 1113 696
                                                    , 'timeout': 'failed'  # 1180 945 516 1184 1113 696
                                                    , 'failed': 'failed'  # 1180 945 516 1184 1113 696
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

            # x:748 y:1184
            OperatableStateMachine.add('46_go_home',
                                       TeleportAbsoluteState(turtle_name='turtle1',
                                                             x=5.5,
                                                             y=1.5,
                                                             theta=0.0,
                                                             call_timeout=3.0,
                                                             wait_timeout=3.0,
                                                             service_name='teleport_absolute'),
                                       transitions={'done': 'finished'  # 981 1209 951 1220 1071 1198
                                                    , 'failed': 'failed'  # 1309 941 951 1191 1113 696
                                                    , 'call_timeout': 'failed'  # 1309 941 951 1191 1113 696
                                                    , 'unavailable': 'failed'  # 1309 941 951 1191 1113 696
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'failed': Autonomy.Low,
                                                 'call_timeout': Autonomy.Low,
                                                 'unavailable': Autonomy.Low},
                                       remapping={'pose': 'home_pose'})

            # x:748 y:60
            OperatableStateMachine.add('5_goto_sail2',
                                       TeleportAbsoluteState(turtle_name='turtle1',
                                                             x=1.2,
                                                             y=2.5,
                                                             theta=0.0,
                                                             call_timeout=3.0,
                                                             wait_timeout=3.0,
                                                             service_name='teleport_absolute'),
                                       transitions={'done': '8_pen_blue'  # 850 154 850 114 850 274
                                                    , 'failed': 'failed'  # 1219 387 951 109 1117 666
                                                    , 'call_timeout': 'failed'  # 1219 387 951 109 1117 666
                                                    , 'unavailable': 'failed'  # 1219 387 951 109 1117 666
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'failed': Autonomy.Low,
                                                 'call_timeout': Autonomy.Low,
                                                 'unavailable': Autonomy.Low},
                                       remapping={'pose': 'sail2_pose'})

            # x:748 y:274
            OperatableStateMachine.add('8_pen_blue',
                                       SetPenState(turtle_name='turtle1',
                                                   red=0,
                                                   green=59,
                                                   blue=113,
                                                   width=4,
                                                   enabled=True,
                                                   timeout=3.0),
                                       transitions={'done': '11_draw_sail2'  # 715 301 748 301 617 301
                                                    , 'unavailable': 'failed'  # 924 474 846 329 1077 673
                                                    , 'timeout': 'failed'  # 924 474 846 329 1077 673
                                                    , 'failed': 'failed'  # 924 474 846 329 1077 673
                                                    },
                                       autonomy={'done': Autonomy.Low,
                                                 'unavailable': Autonomy.Low,
                                                 'timeout': Autonomy.Low,
                                                 'failed': Autonomy.Low})

        with _state_machine:
            # x:80 y:60
            OperatableStateMachine.add('ThreeSails',
                                       _sm_threesails_0,
                                       transitions={'finished': 'finished'  # 225 200 195 100 315 300
                                                    , 'failed': 'failed'  # 227 77 195 80 321 74
                                                    },
                                       autonomy={'finished': Autonomy.Inherit,
                                                 'failed': Autonomy.Inherit},
                                       remapping={'sail0_pose': 'sail0_pose',
                                                  'sail1_pose': 'sail1_pose',
                                                  'sail2_pose': 'sail2_pose',
                                                  'home_pose': 'home_pose'})

        return _state_machine

    # Private functions can be added inside the following tags
    # [MANUAL_FUNC]


    # [/MANUAL_FUNC]
