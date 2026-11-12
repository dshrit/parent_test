"""Usage:  python run.py solution.py"""
import argparse
import os
import runpy
import traceback

import robot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("solution")
    ap.add_argument("--no-open", action="store_true", help="don't open the browser")
    args = ap.parse_args()

    robot.MANAGED = True
    robot.reset()
    try:
        runpy.run_path(args.solution, run_name="__main__")
    except robot.RobotError:
        pass                                   # already recorded in the log
    except Exception as e:                     # typo, NameError, etc.
        robot.note_crash(f"{type(e).__name__}: {e}")
        traceback.print_exc()

    name = os.path.splitext(os.path.basename(args.solution))[0]
    res = robot.report(name=name, open_browser=not args.no_open)
    raise SystemExit(0 if res["passed"] else 1)


if __name__ == "__main__":
    main()