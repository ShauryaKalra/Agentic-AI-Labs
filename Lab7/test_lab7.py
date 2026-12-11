"""Offline checks for the Lab 7 behaviour tree. Run with: pytest -q"""
import py_trees
from py_trees.common import Status

import lab7_behavior_tree as bt


def run(key, **kw):
    return bt.run_scenario(key, delay=0, show_tree=False, **kw)


def test_normal_delivery_finishes_at_the_dock():
    r = run("normal")
    assert r["finished"] and r["parcel"] == "delivered" and r["position"] == "dock"
    assert r["route"] == "A"


def test_low_battery_recharges_before_the_job():
    r = run("low_battery")
    assert r["finished"] and r["parcel"] == "delivered"
    # the very first thing the robot did was go to the dock, and it got to 100%
    assert r["log"][0].startswith("battery 15%")
    assert r["log"].index("battery full") < r["log"].index("parcel picked up at the office")


def test_obstacle_makes_the_robot_reroute():
    r = run("obstacle")
    assert r["finished"] and r["route"] == "B"
    assert "re-routing from A to B" in r["log"]


def test_both_routes_blocked_robot_waits_then_continues():
    r = run("all_blocked")
    assert r["finished"] and r["route"] == "A"


def test_broken_dock_times_out_and_robot_does_not_start_job():
    r = bt.run_scenario("dock_fault", ticks=8, delay=0.05, show_tree=False, dock_timeout=0.2)
    assert not r["finished"]
    assert r["parcel"] == "waiting" and r["battery_end"] == 15


def test_root_is_a_selector_with_recharge_first():
    bt.reset_blackboard({})
    root = bt.build_tree()
    assert isinstance(root, py_trees.composites.Selector)
    assert [c.name for c in root.children] == ["Recharge", "DeliveryJob", "IdleAtDock"]


def test_battery_drops_while_moving():
    bt.reset_blackboard({"battery": 80})
    move = bt.MoveToDestination()
    move.setup_with_descendants()
    move.tick_once()  # one tick of just this behaviour
    assert move.status == Status.RUNNING
    world = bt.bb_client("check", read=("battery",))
    assert world.battery == 80 - bt.MOVE_COST
