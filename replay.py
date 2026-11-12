"""Optional animated replay:  python replay.py results/name.json"""
import json
import sys
import turtle

import robot

CELL = 40
log = json.load(open(sys.argv[1]))["log"]
rows, cols = len(robot.MAZE), len(robot.MAZE[0])
ox, oy = -cols * CELL / 2, rows * CELL / 2

def xy(r, c):
    return ox + c * CELL + CELL / 2, oy - r * CELL - CELL / 2

t = turtle.Turtle(visible=False); t.speed(0); t.penup()
turtle.tracer(0)
for r, row in enumerate(robot.MAZE):
    for c, ch in enumerate(row):
        x, y = xy(r, c)
        t.goto(x - CELL / 2, y - CELL / 2); t.pendown()
        t.fillcolor({"#": "black", "E": "green", "D": "gold"}.get(ch, "white"))
        t.begin_fill()
        for _ in range(4):
            t.forward(CELL); t.left(90)
        t.end_fill(); t.penup()
turtle.tracer(1)

bot = turtle.Turtle(shape="turtle"); bot.color("red"); bot.penup(); bot.speed(3)
bot.goto(*xy(*robot._find("S")))
bot.setheading({"N": 90, "E": 0, "S": 270, "W": 180}[robot.START_HEADING])
bot.pendown()
for e in log:
    if e["ok"]:
        bot.goto(*xy(e["row"], e["col"]))
        bot.setheading({"N": 90, "E": 0, "S": 270, "W": 180}[e["heading"]])
turtle.done()