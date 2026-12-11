"""Lab 7: a behaviour tree for a campus delivery robot (py_trees).

The robot waits at its charging dock, drives to the campus office, picks up a
parcel, takes one of two routes to a staff room, delivers the parcel and comes
back to the dock. A low battery always wins over the delivery.

Tree shape (? = selector / fallback, -> = sequence):

    ? Robot                          root, checks children left to right every tick
    |-- -> Recharge                  only runs when the battery is low
    |      |-- Inverter(BatteryOK)   "battery is NOT ok"
    |      '-- Timeout(GoToDock)     drive to the dock and charge to 100%
    |-- -> DeliveryJob               the normal job
    |      |-- BatteryGuard          BatteryOK again, never start on a low battery
    |      |-- ParcelAvailable
    |      |-- PickParcel
    |      |-- Retry(-> TravelLeg)   wait or re-route when the path is blocked
    |      |      |-- ? FindPath
    |      |      |      |-- PathClear
    |      |      |      '-- SwitchRoute
    |      |      '-- MoveToDestination
    |      |-- DeliverParcel
    |      '-- ReturnToDock
    '-- IdleAtDock                   nothing left to do

Run:
    python lab7_behavior_tree.py                 # all three scenarios, 0.5 s per tick
    python lab7_behavior_tree.py --scenario obstacle --delay 0
    python lab7_behavior_tree.py --render        # also save the tree diagram (needs Graphviz)
    python lab7_behavior_tree.py --scenario dock_fault --dock-timeout 2   # extra: Timeout in action
"""
from __future__ import annotations

import argparse
import time

import py_trees
from py_trees.common import Access, Status

# ---------------------------------------------------------------------------
# The "world": fixed facts about the campus. Nothing here changes while the
# robot runs, so it is fine as a constant. Everything that DOES change lives on
# the blackboard.
# ---------------------------------------------------------------------------
LOW_BATTERY = 20            # below this the robot must recharge (the brief's 20%)
MOVE_COST = 5               # battery used for each step along a route
DOCK_DRIVE_TICKS = 2        # ticks needed to drive back to the dock
CHARGE_PER_TICK = 25        # battery gained per tick while docked

# Two ways from the office to the staff room. Each list is the waypoints the
# robot passes, one per tick.
ROUTES = {
    "A": ["main corridor", "library block", "stairwell", "staff room B-12"],
    "B": ["lawn path", "admin block", "goods lift", "staff room B-12"],
}

# Every key a behaviour may read or write. Keeping them in one place makes the
# blackboard easy to explain in the viva.
BB_KEYS = (
    "battery",         # int, 0..100
    "charging",        # bool, True while the robot is docked and topping up
    "parcel_status",   # "none" | "waiting" | "carried" | "delivered"
    "position",        # str, where the robot is now
    "route",           # str, the route it is using ("A" or "B")
    "step",            # int, how many waypoints of the route are done
    "obstacle",        # bool, the sensor flag for the current route
    "blocked_routes",  # set of routes the world has blocked right now
    "dock_working",    # bool, False simulates a broken charger
    "log",             # list of short event strings, for the report
)


def bb_client(name: str, read: tuple = (), write: tuple = ()) -> py_trees.blackboard.Client:
    """Make a blackboard client that may only touch the keys it declares.

    py_trees raises an error if a behaviour reads or writes a key it did not
    register, which stops behaviours from quietly sharing global state.
    """
    client = py_trees.blackboard.Client(name=name)
    for key in read:
        client.register_key(key=key, access=Access.READ)
    for key in write:
        client.register_key(key=key, access=Access.WRITE)  # WRITE also allows reading
    return client


def note(bb, text: str) -> None:
    """Add one line to the shared event log (the log list lives on the blackboard)."""
    bb.log = bb.log + [text]


# ---------------------------------------------------------------------------
# Conditions: they only look at the blackboard and answer SUCCESS or FAILURE.
# A condition never returns RUNNING because checking is instant.
# ---------------------------------------------------------------------------
class BatteryOK(py_trees.behaviour.Behaviour):
    """SUCCESS if the battery is fine. While the robot is charging it counts as
    not fine, so charging always finishes at 100% instead of stopping at 20%."""

    def __init__(self, name: str = "BatteryOK"):
        super().__init__(name)
        self.bb = bb_client(name, read=("battery", "charging"))

    def update(self) -> Status:
        if self.bb.charging or self.bb.battery < LOW_BATTERY:
            self.feedback_message = f"battery {self.bb.battery}% (low or charging)"
            return Status.FAILURE
        self.feedback_message = f"battery {self.bb.battery}%"
        return Status.SUCCESS


class ParcelAvailable(py_trees.behaviour.Behaviour):
    """SUCCESS while there is a parcel to deliver (waiting or already on board)."""

    def __init__(self, name: str = "ParcelAvailable"):
        super().__init__(name)
        self.bb = bb_client(name, read=("parcel_status",))

    def update(self) -> Status:
        self.feedback_message = f"parcel {self.bb.parcel_status}"
        if self.bb.parcel_status in ("waiting", "carried"):
            return Status.SUCCESS
        return Status.FAILURE


class PathClear(py_trees.behaviour.Behaviour):
    """Reads the obstacle sensor for the current route and stores the flag."""

    def __init__(self, name: str = "PathClear"):
        super().__init__(name)
        self.bb = bb_client(name, read=("route", "blocked_routes"), write=("obstacle", "log"))  # write includes read

    def update(self) -> Status:
        # The "sensor": is the route we are on blocked right now?
        seen_before = self.bb.obstacle
        self.bb.obstacle = self.bb.route in self.bb.blocked_routes
        if self.bb.obstacle:
            self.feedback_message = f"route {self.bb.route} blocked"
            if not seen_before:                 # log it once, not on every tick
                note(self.bb, f"obstacle seen on route {self.bb.route}")
            return Status.FAILURE
        self.feedback_message = f"route {self.bb.route} clear"
        return Status.SUCCESS


# ---------------------------------------------------------------------------
# Actions: they change the blackboard. Long actions return RUNNING until done.
# ---------------------------------------------------------------------------
class GoToDock(py_trees.behaviour.Behaviour):
    """Drive back to the dock, then charge until the battery is full."""

    def __init__(self, name: str = "GoToDock"):
        super().__init__(name)
        self.bb = bb_client(name, read=("dock_working",), write=("battery", "charging", "position", "log"))
        self.drive_left = 0

    def initialise(self) -> None:
        # initialise() runs once each time the behaviour starts fresh.
        self.drive_left = 0 if self.bb.position == "dock" else DOCK_DRIVE_TICKS
        note(self.bb, f"battery {self.bb.battery}%: heading to the dock")

    def update(self) -> Status:
        if self.drive_left > 0:                       # still on the way
            self.drive_left -= 1
            self.bb.position = "on the way to dock" if self.drive_left else "dock"
            self.feedback_message = "driving to dock"
            return Status.RUNNING
        self.bb.position = "dock"
        self.bb.charging = True
        if not self.bb.dock_working:                  # charger fault: nothing happens
            self.feedback_message = "dock not responding"
            return Status.RUNNING                     # the Timeout above will catch this
        self.bb.battery = min(100, self.bb.battery + CHARGE_PER_TICK)
        if self.bb.battery < 100:
            self.feedback_message = f"charging, {self.bb.battery}%"
            return Status.RUNNING
        self.bb.charging = False                      # full: let BatteryOK pass again
        note(self.bb, "battery full")
        self.feedback_message = "charged"
        return Status.SUCCESS


class PickParcel(py_trees.behaviour.Behaviour):
    """Drive to the office (one tick) and load the parcel."""

    def __init__(self, name: str = "PickParcel"):
        super().__init__(name)
        self.bb = bb_client(name, write=("parcel_status", "position", "log"))

    def update(self) -> Status:
        if self.bb.parcel_status == "carried":        # already on board after a recharge
            return Status.SUCCESS
        if self.bb.position != "office":
            self.bb.position = "office"
            self.feedback_message = "driving to the office"
            return Status.RUNNING
        self.bb.parcel_status = "carried"
        note(self.bb, "parcel picked up at the office")
        self.feedback_message = "parcel loaded"
        return Status.SUCCESS


class SwitchRoute(py_trees.behaviour.Behaviour):
    """The current route is blocked: pick another route that is clear.
    FAILURE if every route is blocked, which makes the Retry decorator wait."""

    def __init__(self, name: str = "SwitchRoute"):
        super().__init__(name)
        self.bb = bb_client(name, read=("blocked_routes",), write=("route", "step", "obstacle", "log"))

    def update(self) -> Status:
        for route in ROUTES:
            if route != self.bb.route and route not in self.bb.blocked_routes:
                note(self.bb, f"re-routing from {self.bb.route} to {route}")
                self.bb.route = route
                self.bb.step = 0                       # new route: start its waypoints
                self.bb.obstacle = False               # the new route is clear
                self.feedback_message = f"now on route {route}"
                return Status.SUCCESS
        self.feedback_message = "every route blocked, waiting"
        return Status.FAILURE


class MoveToDestination(py_trees.behaviour.Behaviour):
    """Move one waypoint per tick. RUNNING until the staff room is reached.
    Each tick costs battery. If an obstacle appears mid-way it returns FAILURE
    so the tree above can decide what to do."""

    def __init__(self, name: str = "MoveToDestination"):
        super().__init__(name)
        self.bb = bb_client(
            name,
            read=("route", "blocked_routes"),
            write=("battery", "position", "step", "obstacle", "log"),
        )

    def update(self) -> Status:
        if self.bb.route in self.bb.blocked_routes:   # something stepped into the path
            self.bb.obstacle = True
            note(self.bb, f"blocked while moving on route {self.bb.route}")
            self.feedback_message = "blocked"
            return Status.FAILURE
        waypoints = ROUTES[self.bb.route]
        self.bb.position = waypoints[self.bb.step]
        self.bb.step += 1
        self.bb.battery -= MOVE_COST
        if self.bb.step < len(waypoints):
            self.feedback_message = f"at {self.bb.position}, battery {self.bb.battery}%"
            return Status.RUNNING
        note(self.bb, f"reached {self.bb.position} by route {self.bb.route}")
        self.feedback_message = "arrived"
        return Status.SUCCESS


class DeliverParcel(py_trees.behaviour.Behaviour):
    """Hand over the parcel. Only valid at the staff room."""

    def __init__(self, name: str = "DeliverParcel"):
        super().__init__(name)
        self.bb = bb_client(name, read=("position",), write=("parcel_status", "log"))

    def update(self) -> Status:
        if self.bb.position != ROUTES["A"][-1]:
            self.feedback_message = "not at the staff room"
            return Status.FAILURE
        self.bb.parcel_status = "delivered"
        note(self.bb, "parcel delivered")
        self.feedback_message = "delivered"
        return Status.SUCCESS


class ReturnToDock(py_trees.behaviour.Behaviour):
    """Drive home after the job. Takes DOCK_DRIVE_TICKS ticks."""

    def __init__(self, name: str = "ReturnToDock"):
        super().__init__(name)
        self.bb = bb_client(name, write=("position", "battery", "step", "log"))
        self.left = 0

    def initialise(self) -> None:
        self.left = DOCK_DRIVE_TICKS

    def update(self) -> Status:
        self.left -= 1
        self.bb.battery -= 2
        if self.left > 0:
            self.bb.position = "on the way to dock"
            self.feedback_message = "driving home"
            return Status.RUNNING
        self.bb.position = "dock"
        self.bb.step = 0
        note(self.bb, "back at the dock, job done")
        self.feedback_message = "home"
        return Status.SUCCESS


class IdleAtDock(py_trees.behaviour.Behaviour):
    """Last fallback: nothing to deliver, so stay docked. Always SUCCESS."""

    def __init__(self, name: str = "IdleAtDock"):
        super().__init__(name)
        self.bb = bb_client(name, read=("position",))

    def update(self) -> Status:
        self.feedback_message = f"idle at {self.bb.position}"
        return Status.SUCCESS


# ---------------------------------------------------------------------------
# Building the tree
# ---------------------------------------------------------------------------
def build_tree(retries: int = 3, dock_timeout: float = 10.0) -> py_trees.behaviour.Behaviour:
    # DECORATOR 1, Inverter: the recharge branch needs "battery is LOW".
    # Instead of writing a second condition class (BatteryLow), the Inverter
    # flips BatteryOK: SUCCESS becomes FAILURE and FAILURE becomes SUCCESS.
    battery_low = py_trees.decorators.Inverter(name="BatteryLow?", child=BatteryOK())

    # DECORATOR 2, Timeout: if the dock is unreachable or charging stalls, the
    # robot should not sit in this branch forever. After dock_timeout seconds
    # the Timeout turns RUNNING into FAILURE so someone can see the fault.
    # (Charging from 15% takes about 6 ticks = 3 s at 0.5 s a tick.)
    go_to_dock = py_trees.decorators.Timeout(name="DockTimeout", child=GoToDock(), duration=dock_timeout)

    # memory=False: re-check the battery on EVERY tick, so the recharge branch
    # can interrupt the delivery as soon as the battery drops.
    recharge = py_trees.composites.Sequence(name="Recharge", memory=False, children=[battery_low, go_to_dock])

    # FindPath: use the current route if it is clear, otherwise switch route.
    find_path = py_trees.composites.Selector(name="FindPath", memory=False, children=[PathClear(), SwitchRoute()])
    travel_leg = py_trees.composites.Sequence(name="TravelLeg", memory=True, children=[find_path, MoveToDestination()])

    # DECORATOR 3, Retry: an obstacle makes TravelLeg fail. Retry turns that
    # failure into RUNNING and starts TravelLeg again on the next tick, which
    # is the robot "waiting a moment and trying another route". After
    # `retries` failures it gives up and lets the failure through.
    travel = py_trees.decorators.Retry(name=f"Retry x{retries}", child=travel_leg, num_failures=retries)

    # memory=True: steps that already succeeded (e.g. PickParcel) are not
    # repeated on later ticks; the sequence resumes at the running child.
    delivery = py_trees.composites.Sequence(
        name="DeliveryJob",
        memory=True,
        # BatteryOK is checked again here as a guard: if the dock timed out the
        # battery is still low, and the robot must not start the job like that.
        children=[BatteryOK(name="BatteryGuard"), ParcelAvailable(), PickParcel(), travel, DeliverParcel(), ReturnToDock()],
    )

    # Root selector: tries Recharge first, so a low battery always has priority.
    return py_trees.composites.Selector(name="Robot", memory=False, children=[recharge, delivery, IdleAtDock()])


# ---------------------------------------------------------------------------
# Scenarios: the starting blackboard, plus "world events" that change the
# blackboard during the run (for example an obstacle appearing at tick 4).
# ---------------------------------------------------------------------------
SCENARIOS = {
    "normal": {
        "title": "a) Normal delivery",
        "start": {"battery": 80},
        "events": {},
    },
    "low_battery": {
        "title": "b) Low battery at the start",
        "start": {"battery": 15},
        "events": {},
    },
    "obstacle": {
        "title": "c) Obstacle on the path",
        "start": {"battery": 80},
        # Tick 4: a cleaning trolley blocks the stairwell on route A while the robot is on it.
        "events": {4: {"blocked_routes": {"A"}}},
    },
    "all_blocked": {
        "title": "d) Extra: both routes blocked, then route A clears",
        "start": {"battery": 80},
        # Tick 3: a fire drill closes both routes. Tick 9: route A opens again.
        "events": {3: {"blocked_routes": {"A", "B"}}, 9: {"blocked_routes": set()}},
    },
    "dock_fault": {
        "title": "e) Extra: low battery and the charger is broken",
        "start": {"battery": 15, "dock_working": False},
        "events": {},
    },
}


def reset_blackboard(start: dict) -> py_trees.blackboard.Client:
    """Clear the blackboard and write the starting state of a scenario."""
    py_trees.blackboard.Blackboard.clear()
    world = bb_client("World", write=BB_KEYS)
    world.battery = 80
    world.charging = False
    world.parcel_status = "waiting"
    world.position = "dock"
    world.route = "A"
    world.step = 0
    world.obstacle = False
    world.blocked_routes = set()
    world.dock_working = True
    world.log = []
    for key, value in start.items():
        setattr(world, key, value)
    return world


def state_line(world) -> str:
    return (
        f"battery={world.battery}%  position={world.position}  parcel={world.parcel_status}  "
        f"route={world.route}  obstacle={world.obstacle}"
    )


def run_scenario(key: str, ticks: int = 20, delay: float = 0.5, show_tree: bool = True,
                 dock_timeout: float = 10.0) -> dict:
    """Tick the tree up to `ticks` times. Stops early once the robot is idle
    at the dock with nothing left to do. Returns a summary for the README/tests."""
    scenario = SCENARIOS[key]
    world = reset_blackboard(scenario["start"])
    root = build_tree(dock_timeout=dock_timeout)
    tree = py_trees.trees.BehaviourTree(root)
    tree.setup(timeout=5)

    print("=" * 72)
    print(f"SCENARIO {scenario['title']}")
    print(f"start: {state_line(world)}")
    print("=" * 72)

    lowest = world.battery
    finished_at = None
    for tick in range(1, ticks + 1):
        for k, v in scenario["events"].get(tick, {}).items():   # world changes before the tick
            setattr(world, k, v)
            print(f"** world event at tick {tick}: {k} = {v}")
            world.log = world.log + [f"world: {k} = {v}"]
        tree.tick()
        lowest = min(lowest, world.battery)
        print(f"\n--- tick {tick} --- root: {root.status.value}")
        if show_tree:
            print(py_trees.display.unicode_tree(root, show_status=True))
        print(state_line(world))
        # Done: idle at the dock and the parcel is no longer waiting or carried.
        if root.children[2].status == Status.SUCCESS and world.parcel_status not in ("waiting", "carried"):
            finished_at = tick
            break
        if delay:
            time.sleep(delay)

    print("\nevent log:")
    for line in world.log:
        print(f"  - {line}")
    summary = {
        "scenario": key,
        "ticks": finished_at or ticks,
        "finished": finished_at is not None,
        "parcel": world.parcel_status,
        "position": world.position,
        "battery_end": world.battery,
        "battery_lowest": lowest,
        "route": world.route,
        "log": list(world.log),
    }
    print(f"\nsummary: {summary['ticks']} ticks, parcel {summary['parcel']}, "
          f"ended at {summary['position']}, battery {summary['battery_end']}%\n")
    return summary


def save_diagram(target_dir: str = "screenshots") -> None:
    """Save the tree as an image (needs Graphviz installed) and as plain text."""
    import os

    os.makedirs(target_dir, exist_ok=True)
    reset_blackboard({})
    root = build_tree()
    with open(os.path.join(target_dir, "tree_ascii.txt"), "w", encoding="utf-8") as f:
        f.write(py_trees.display.ascii_tree(root))
    try:
        py_trees.display.render_dot_tree(root, name="delivery_robot_tree", target_directory=target_dir)
        print(f"diagram saved in {target_dir}/delivery_robot_tree.png")
    except Exception as err:  # Graphviz missing: the text version is still saved
        print(f"could not render the image ({err}); saved {target_dir}/tree_ascii.txt instead")


def main() -> None:
    parser = argparse.ArgumentParser(description="Campus delivery robot behaviour tree")
    parser.add_argument("--scenario", choices=[*SCENARIOS, "all"], default="all")
    parser.add_argument("--ticks", type=int, default=20)
    parser.add_argument("--delay", type=float, default=0.5, help="seconds between ticks")
    parser.add_argument("--dock-timeout", type=float, default=10.0, help="seconds before the Timeout gives up on the dock")
    parser.add_argument("--render", action="store_true", help="save the tree diagram to screenshots/")
    args = parser.parse_args()

    if args.render:
        save_diagram()
    keys = ["normal", "low_battery", "obstacle"] if args.scenario == "all" else [args.scenario]
    for key in keys:
        run_scenario(key, ticks=args.ticks, delay=args.delay, dock_timeout=args.dock_timeout)


if __name__ == "__main__":
    main()
