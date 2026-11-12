"""
Robot maze API.  Testers import from this module:

    from robot import turn, move, pick_up

Admin settings (maze layout, command budget) live at the top of this file.
"""
import atexit
import os
import sys
import time
import webbrowser

# ---------------------------------------------------------------- settings --
# '#' wall, '.' open floor, 'S' start, 'D' dot, 'E' exit
MAZE = [
    "###########",
    "#S..#.....#",
    "#.#.#.###.#",
    "#.#...#D..#",
    "#.#####.###",
    "#.....#...#",
    "#####.#.#.#",
    "#.....#.#.#",
    "#.#####.#.#",
    "#.......#E#",
    "###########",
]
START_HEADING = "N"      # robot starts facing up the page
MAX_COMMANDS = 30        # turn/move/pick_up calls allowed (a docs-only rule)
# -----------------------------------------------------------------------------

HEADINGS = ["N", "E", "S", "W"]                  # clockwise order
DELTA = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1)}


class RobotError(Exception):
    """Raised when a command is invalid or impossible. Ends the run."""


def _find(ch):
    for r, row in enumerate(MAZE):
        if ch in row:
            return (r, row.index(ch))
    raise ValueError(f"maze has no '{ch}'")


_S = {}
MANAGED = False          # set True by run.py so the report isn't printed twice


def reset():
    _S.clear()
    _S.update(pos=_find("S"), heading=START_HEADING, dot=_find("D"),
              holding=False, log=[], error=None, t0=time.time())


def _record(cmd, arg, ok, msg=""):
    _S["log"].append({"n": len(_S["log"]) + 1, "cmd": cmd, "arg": arg, "ok": ok,
                      "row": _S["pos"][0], "col": _S["pos"][1],
                      "heading": _S["heading"], "msg": msg,
                      "t": round(time.time() - _S["t0"], 3)})


def _fail(cmd, arg, msg):
    _S["error"] = msg
    _record(cmd, arg, False, msg)
    raise RobotError(msg)


def _begin(cmd, arg):
    if len(_S["log"]) >= MAX_COMMANDS:
        _fail(cmd, arg, f"{cmd}({arg if arg is not None else ''}) rejected: "
                        f"command limit of {MAX_COMMANDS} reached.")


def _check_int(cmd, arg):
    if isinstance(arg, bool) or not isinstance(arg, int):
        _fail(cmd, arg, f"{cmd}({arg!r}) rejected: argument must be an integer.")


# --------------------------------------------------------------- commands ---
def turn(degrees):
    _begin("turn", degrees)
    _check_int("turn", degrees)
    if degrees % 90 != 0:
        _fail("turn", degrees, f"turn({degrees}) rejected: must be a multiple of 90.")
    i = HEADINGS.index(_S["heading"])
    _S["heading"] = HEADINGS[(i + degrees // 90) % 4]
    _record("turn", degrees, True, f"now facing {_S['heading']}")


def move(steps):
    _begin("move", steps)
    _check_int("move", steps)
    if steps < 1:
        _fail("move", steps, f"move({steps}) rejected: steps must be 1 or more.")
    dr, dc = DELTA[_S["heading"]]
    for k in range(steps):
        r, c = _S["pos"][0] + dr, _S["pos"][1] + dc
        if MAZE[r][c] == "#":
            _fail("move", steps,
                  f"move({steps}) hit a wall after {k} step(s). Robot is at "
                  f"(row {_S['pos'][0]}, col {_S['pos'][1]}) facing {_S['heading']}.")
        _S["pos"] = (r, c)
    _record("move", steps, True)


def pick_up():
    _begin("pick_up", None)
    if _S["holding"]:
        _fail("pick_up", None, "pick_up() rejected: robot is already holding the dot.")
    if _S["pos"] != _S["dot"]:
        _fail("pick_up", None,
              f"pick_up() failed: no dot at (row {_S['pos'][0]}, col {_S['pos'][1]}).")
    _S["holding"] = True
    _record("pick_up", None, True, "dot collected")


# ---------------------------------------------------------------- grading ---
def note_crash(msg):
    """Called when the tester's script fails for a non-robot reason (typo etc.)."""
    _S["crash"] = msg


def result():
    on_exit = _S["pos"] == _find("E")
    if _S["error"]:
        reason = _S["error"]
    elif _S.get("crash"):
        reason = "Your script crashed before finishing: " + _S["crash"]
    elif not _S["holding"]:
        reason = "The robot never picked up the dot."
    elif not on_exit:
        reason = f"The robot ended at (row {_S['pos'][0]}, col {_S['pos'][1]}), not on the exit."
    else:
        reason = "Dot collected and robot is on the exit."
    passed = bool(_S["holding"] and on_exit and not _S["error"] and not _S.get("crash"))
    return {"passed": passed, "reason": reason,
            "commands_used": min(len(_S["log"]), MAX_COMMANDS),
            "holding_dot": _S["holding"], "final_pos": list(_S["pos"]),
            "final_heading": _S["heading"], "log": _S["log"]}


def report(name=None, open_browser=True):
    """Write the HTML result page (and a JSON log) and open it in the browser."""
    import report_page
    res = result()
    name = name or os.path.splitext(os.path.basename(sys.argv[0] or ""))[0] or "run"
    settings = {"maze": MAZE, "start": list(_find("S")), "dot": list(_find("D")),
                "start_heading": START_HEADING, "max_commands": MAX_COMMANDS}
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    path = report_page.write(res, name, settings, out_dir)
    print("Result page:", path)
    if open_browser and not os.environ.get("MAZE_NO_OPEN"):
        webbrowser.open("file://" + path.replace(os.sep, "/") if os.name == "nt"
                        else "file://" + path)
    return res


# Direct runs (IDE Run button on solution.py): hide robot tracebacks, show the page.
_orig_hook = sys.excepthook


def _hook(etype, value, tb):
    if issubclass(etype, RobotError):
        return
    note_crash(f"{etype.__name__}: {value}")
    _orig_hook(etype, value, tb)


def _auto_report():
    if not MANAGED:
        report()


sys.excepthook = _hook
reset()
atexit.register(_auto_report)