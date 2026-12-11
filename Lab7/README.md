# Lab 7: Implementing Behavior Trees with Python for Autonomous Agents

Subject: Agentic AI (BDA403-6N)  
Student: Shaurya Kalra  
Registration number: 24215223

## Application: Campus Delivery Robot
A robot waits at its charging dock, drives to the campus office, picks up a parcel, takes one of two routes to staff room B-12, delivers it and drives back to the dock. A low battery always comes first. If the path is blocked, it waits or takes the other route.

The whole robot is one behaviour tree built with `py_trees` 2.x. No API key is needed.

## Tree design
![Behaviour tree](screenshots/delivery_robot_tree.png)

```
[o] Robot                       Selector (fallback), memory off: re-checked every tick
    [-] Recharge                Sequence, memory off
        -^- BatteryLow?         Inverter decorator around BatteryOK
            --> BatteryOK
        -^- DockTimeout         Timeout decorator (10 s)
            --> GoToDock
    {-} DeliveryJob             Sequence, memory on: resumes where it left off
        --> BatteryGuard        BatteryOK again: never start the job on a low battery
        --> ParcelAvailable
        --> PickParcel
        -^- Retry x3            Retry decorator
            {-} TravelLeg       Sequence, memory on
                [o] FindPath    Selector
                    --> PathClear
                    --> SwitchRoute
                --> MoveToDestination
        --> DeliverParcel
        --> ReturnToDock
    --> IdleAtDock              last fallback, nothing to do
```

`[o]` selector, `{-}` sequence with memory, `[-]` sequence without memory, `-^-` decorator, `-->` behaviour.

### Behaviours
| Behaviour | Type | Returns |
|---|---|---|
| `BatteryOK` | Condition | SUCCESS if battery is at least 20% and the robot is not mid-charge |
| `ParcelAvailable` | Condition | SUCCESS if a parcel is waiting or on board |
| `PathClear` | Condition | SUCCESS if the current route is not blocked; writes the `obstacle` flag |
| `GoToDock` | Action | RUNNING while driving and charging, SUCCESS at 100% |
| `PickParcel` | Action | RUNNING for one tick (driving to the office), then SUCCESS |
| `SwitchRoute` | Action | SUCCESS if another route is clear, FAILURE if every route is blocked |
| `MoveToDestination` | Action | RUNNING one waypoint per tick (5% battery each), SUCCESS on arrival, FAILURE if blocked mid-way |
| `DeliverParcel` | Action | SUCCESS at the staff room |
| `ReturnToDock` | Action | RUNNING for one tick, then SUCCESS at the dock |
| `IdleAtDock` | Action | Always SUCCESS |

### Why a selector at the root
A selector runs its children left to right and stops at the first one that does not fail. `Recharge` is first, so it gets the first chance every tick. When the battery is fine, `BatteryLow?` fails, `Recharge` fails, and the selector moves on to `DeliveryJob`. When the battery is low, `Recharge` takes over, even in the middle of a delivery, because the root has memory switched off and checks the battery again on every tick.

### Blackboard
All state lives on the `py_trees` blackboard. Each behaviour registers only the keys it needs, with READ or WRITE access, and `py_trees` raises an error if it touches anything else. There are no global variables for robot state.

| Key | Meaning | Written by |
|---|---|---|
| `battery` | 0 to 100 | `GoToDock`, `MoveToDestination`, `ReturnToDock` |
| `charging` | True while docked and charging | `GoToDock` |
| `parcel_status` | waiting, carried or delivered | `PickParcel`, `DeliverParcel` |
| `position` | where the robot is | the movement actions |
| `route`, `step` | current route (A or B) and waypoints done | `SwitchRoute`, `MoveToDestination` |
| `obstacle` | sensor flag for the current route | `PathClear`, `MoveToDestination`, `SwitchRoute` |
| `blocked_routes`, `dock_working` | the world (changed by scenario events) | the scenario runner |
| `log` | short event messages for the report | most behaviours |

`MoveToDestination` returns RUNNING for three ticks (four waypoints) and takes 5% battery on each tick.

### Decorators and why each one is there
| Decorator | Around | Why |
|---|---|---|
| `Inverter` | `BatteryOK` | The recharge branch needs "battery is low". Flipping `BatteryOK` avoids writing a second, opposite condition that could drift out of sync with the first. |
| `Retry(num_failures=3)` | `TravelLeg` | An obstacle makes the leg fail. Retry turns that failure into RUNNING and tries again on the next tick, where `FindPath` switches to route B. If both routes are blocked, the robot waits; after 3 failures it lets the job fail and tries again later. |
| `Timeout(10 s)` | `GoToDock` | If the charger is broken the robot would sit in the recharge branch for ever. The timeout turns that into a FAILURE that shows up in the tree. `BatteryGuard` then stops the robot from starting the delivery on a low battery. |

## Execution
```bash
cd Lab7
pip install -r requirements.txt
python lab7_behavior_tree.py                       # scenarios a, b, c: up to 20 ticks, 0.5 s apart
python lab7_behavior_tree.py --scenario obstacle   # one scenario
python lab7_behavior_tree.py --render              # also save the tree diagram (needs Graphviz)
python lab7_behavior_tree.py --scenario dock_fault --dock-timeout 2   # extra: the Timeout firing
pytest -q                                          # 7 offline tests
```
Each tick prints `py_trees.display.unicode_tree(root, show_status=True)` and a line with the blackboard values. A run stops early once the robot is idle at the dock with nothing left to deliver.

## Scenario results
Full printouts are in [outputs/](outputs/).

| Scenario | Start | What the tree did | Ticks | Battery at end |
|---|---|---|---|---|
| a) Normal delivery | battery 80% | Picked up, went by route A, delivered, came home | 7 | 56% |
| b) Low battery at the start | battery 15% | `Recharge` won at the root: charged 15 to 100% in 4 ticks, then ran the normal job | 11 | 76% |
| c) Obstacle on the path | battery 80%, route A blocked at tick 4 | `MoveToDestination` failed, `Retry` re-ran the leg, `PathClear` failed, `SwitchRoute` chose route B, delivered | 10 | 46% |
| d) Extra: both routes blocked | both blocked at tick 3, A opens at tick 9 | Waited in the main corridor; Retry gave up twice, the job restarted and resumed on A once it cleared | 13 | 56% |
| e) Extra: broken charger | battery 15%, dock not working | Timeout fired, job not started, robot stayed at the dock | did not finish (by design) | 15% |

**Scenario a: normal delivery**

![Scenario a](screenshots/scenario_a_normal.png)

**Scenario b: low battery at the start**

![Scenario b](screenshots/scenario_b_low_battery.png)

**Scenario c: obstacle on the path**

![Scenario c](screenshots/scenario_c_obstacle.png)

These images show the real output of the program, rendered as images. Terminal screenshots from my own machine can replace them.

## How the tree reacted, and BT vs FSM
In the normal run the root selector skipped `Recharge` because the battery was fine, and the memory sequence went through the delivery steps in order, returning RUNNING while the robot moved. With a low battery, the same root selector picked `Recharge` first, and the delivery only started once the battery reached 100%. When an obstacle appeared on route A, `MoveToDestination` failed, `Retry` turned that into RUNNING instead of failing the whole job, and on the next tick `FindPath` fell back from `PathClear` to `SwitchRoute` and the robot carried on by route B.

A finite state machine would need a state for every situation and a transition between every pair of them: low battery while picking up, low battery while moving, obstacle while moving, and so on. Each new behaviour, like a broken charger, adds transitions to many existing states. In the behaviour tree, priorities come from the order of children and recovery comes from selectors and decorators. Adding the charger timeout was one decorator and one guard condition, and no other behaviour changed. Each subtree can also be tested on its own.

## Files
| File | What it holds |
|---|---|
| `lab7_behavior_tree.py` | Behaviours, tree, scenarios, tick loop, diagram export |
| `test_lab7.py` | Offline tests for every scenario and the tree shape |
| `outputs/` | Full printouts of each scenario run |
| `screenshots/` | Tree diagram (`.png`, `.svg`, `.dot`, ASCII) and the scenario runs |

## Limitations
- The world is simulated: routes are lists of waypoints and obstacles are scenario events, not sensor data.
- After switching to route B the robot starts that route from its first waypoint, as if it went back through the office.
- `Timeout` uses real time, so it depends on the tick delay. At 0.5 s a tick, 10 s is about 20 ticks.
