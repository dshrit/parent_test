# Robot Maze Challenge

Program a robot to **pick up the dot** and then **reach the exit**.

## What you do
Edit `solution.py`. Write a list of commands, one per line, using only the three
commands below. You do not need any other Python.

Run your script with the **Run** button in your IDE, or from a terminal:

    python run.py solution.py

When it finishes, a web page opens in your browser showing PASS or FAIL, the
reason, and an animated replay of the robot's run. Click any command in the
list to jump to that point. (If the page does not open by itself, open the
file named in the terminal, under the `results` folder.)

## The map
This is the maze you are solving. It never changes.

```
  (column numbers across the top, row numbers down the side)
                         1
     0 1 2 3 4 5 6 7 8 9 0
   0 # # # # # # # # # # #
   1 # S . . # . . . . . #
   2 # . # . # . # # # . #
   3 # . # . . . # D . . #
   4 # . # # # # # . # # #
   5 # . . . . . # . . . #
   6 # # # # # . # . # . #
   7 # . . . . . # . # . #
   8 # . # # # # # . # . #
   9 # . . . . . . . # E #
  10 # # # # # # # # # # #
```

    #  wall        .  open floor
    S  start (the robot begins here, facing north / up the page)
    D  dot (yellow circle on the result page)
    E  exit

Each character is one cell, and `move(1)` travels exactly one cell. Row and column
numbers (starting at 0 in the top-left) are used in error messages, for example
"Robot is at (row 1, col 1)". The same map is shown on the result page after every run.

## Commands

### `turn(degrees)`
Rotates the robot in place. `degrees` must be an integer that is a multiple of 90.
- A **positive** number turns **clockwise** (to the robot's right).
- A **negative** number turns **counterclockwise** (to the robot's left).
- Turns add up: the robot remembers which way it faces after each command.

### `move(steps)`
Moves the robot forward in the direction it is facing, exactly `steps` cells.
`steps` must be an integer of 1 or more. If the robot hits a wall at any point
during a move, the run ends immediately in failure.

### `pick_up()`
Picks up the dot. The robot must be standing on the dot's cell. Calling it
anywhere else is an error and ends the run.

## Rules
1. The robot starts on `S`, **facing north** (up the page).
2. You win only if, when your script finishes, the robot **is holding the dot**
   **and is standing on the exit**.
3. You have a **limit of 30 commands** in total (every `turn`, `move` and
   `pick_up` counts as one). Going over ends the run.
4. Any invalid command or argument ends the run immediately with an error message.
5. Do not edit `robot.py` or `run.py`.

## Example
    from robot import turn, move, pick_up
    turn(90)    # now facing east
    move(2)     # two cells east