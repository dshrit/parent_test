"""Usage:  python run.py solution.py [--log results/name.json]"""
import argparse
import json
import os
import runpy
import sys
import traceback

import robot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("solution")
    ap.add_argument("--log")
    args = ap.parse_args()

    robot.MANAGED = True
    robot.reset()
    crashed = None
    try:
        runpy.run_path(args.solution, run_name="__main__")
    except robot.RobotError:
        pass                                   # already recorded in the log
    except Exception as e:                     # syntax error, NameError, etc.
        crashed = f"{type(e).__name__}: {e}"
        traceback.print_exc()

    res = robot.report()
    if crashed:
        res["passed"] = False
        res["reason"] = "Script crashed: " + crashed
        print("Script crashed:", crashed)
    res["solution"] = args.solution

    log = args.log or os.path.join(
        "results", os.path.splitext(os.path.basename(args.solution))[0] + ".json")
    os.makedirs(os.path.dirname(log) or ".", exist_ok=True)
    with open(log, "w") as f:
        json.dump(res, f, indent=2)
    print(f"Log written to {log}")
    sys.exit(0 if res["passed"] else 1)


if __name__ == "__main__":
    main()