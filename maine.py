pip install gurobipy

import math
import gurobipy as gp
from gurobipy import GRB
import networkx as nx
import matplotlib.pyplot as plt

NAME = "Maine"
FILE = "maine"
GROUPS = 2
LOWER = 660860
UPPER = 667501
ROOTS = ["M16"]

POPULATION = {"M1": 32856, "M2": 71870, "M3": 54418, "M4": 153923, "M5": 17535, "M6": 38786, "M7": 39736,
    "M8": 52228, "M9": 122151, "M10": 57833, "M11": 34457, "M12": 30768, "M13": 107702,
    "M14": 35293, "M15": 197131, "M16": 281674}

LINES = [("M1", "M2"), ("M1", "M3"), ("M1", "M4"), ("M2", "M4"), ("M2", "M5"), ("M2", "M8"), ("M3",
    "M4"), ("M3", "M6"), ("M3", "M7"), ("M4", "M5"), ("M4", "M6"), ("M4", "M8"), ("M5",
    "M8"), ("M6", "M7"), ("M6", "M8"), ("M6", "M9"), ("M6", "M11"), ("M7", "M11"), ("M8",
    "M9"), ("M8", "M12"), ("M9", "M11"), ("M9", "M12"), ("M9", "M13"), ("M9", "M14"),
    ("M10", "M12"), ("M10", "M13"), ("M10", "M15"), ("M10", "M16"), ("M11", "M14"), ("M12",
    "M13"), ("M13", "M14"), ("M13", "M16"), ("M14", "M16"), ("M15", "M16")]

POSITION = {"M1": (548, 96), "M2": (1071, 98), "M3": (304, 276), "M4": (648, 290), "M5": (1030, 306),
    "M6": (476, 453), "M7": (206, 473), "M8": (1266, 514), "M9": (570, 630), "M10": (1123,
    686), "M11": (269, 692), "M12": (836, 705), "M13": (701, 819), "M14": (352, 886), "M15":
    (1098, 892), "M16": (894, 911)}

MAP_SIZE = (6.4, 4.5)
RESULT_SIZE = (6.4, 4.5)
RESULT_GRID = (1, 1)
RESULT_VIEW = None
PANELS = []
LEGEND = {
    "blue": "Group 1",
    "yellow": "Group 2",
}

COLOURS = {"blue": "#a9cdf2", "red": "#f5aaa3", "yellow": "#f8dc7c"}

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "Liberation Serif", "TeX Gyre Termes"]
plt.rcParams["pdf.fonttype"] = 42

G = nx.Graph(LINES)


def total(counties):
    return sum(POPULATION[i] for i in counties)


def neighbours(piece):
    return set().union(*(G[i] for i in piece)).difference(piece)


def can_be_split(people):
    return math.ceil(people / UPPER) * LOWER <= people


def find_groups(roots, banned):
    model = gp.Model()
    model.Params.OutputFlag = 0
    model.Params.LazyConstraints = 1
    R = range(len(roots))
    x = model.addVars(POPULATION, R, vtype=GRB.BINARY)
    model.addConstrs(x.sum(i, "*") <= 1 for i in POPULATION)
    for r in R:
        people = gp.quicksum(POPULATION[i] * x[i, r] for i in POPULATION)
        model.addConstr(people >= LOWER)
        model.addConstr(people <= UPPER)
        model.addConstr(x[roots[r], r] == 1)
    for old in banned:
        inside = gp.quicksum(x[i, 0] for i in old)
        outside = gp.quicksum(x[i, 0] for i in POPULATION if i not in old)
        model.addConstr(inside + 1 <= len(old) + outside)

    def add_cuts(m, where):
        if where != GRB.Callback.MIPSOL:
            return
        value = m.cbGetSolution(x)
        used = set()
        for r in R:
            group = {i for i in POPULATION if value[i, r] > 0.5}
            used |= group
            for piece in nx.connected_components(G.subgraph(group)):
                if roots[r] not in piece:
                    border = gp.quicksum(x[j, r] for j in neighbours(piece))
                    for i in piece:
                        m.cbLazy(x[i, r] <= border)
        rest = set(POPULATION).difference(used)
        for piece in nx.connected_components(G.subgraph(rest)):
            if not can_be_split(total(piece)):
                border = neighbours(piece)
                taken = gp.quicksum(x[i, r] for i in border for r in R)
                freed = gp.quicksum(x[i, r] for i in piece for r in R)
                m.cbLazy(taken + 1 <= len(border) + freed)

    model.optimize(add_cuts)
    if model.Status == GRB.OPTIMAL:
        return [{i for i in POPULATION if x[i, r].X > 0.5} for r in R]
    if model.Status == GRB.INFEASIBLE:
        return None
    raise RuntimeError("Gurobi stopped before it reached an answer")


def list_choices(root):
    choices = []
    while True:
        answer = find_groups([root], choices)
        if answer is None:
            return choices
        choices.append(answer[0])


def draw(axis, colours, view):
    for a, b in LINES:
        axis.plot(*zip(POSITION[a], POSITION[b]), color="#777777", linewidth=0.9, zorder=1)
    for i, (px, py) in POSITION.items():
        box = dict(boxstyle="round,pad=0.18", facecolor=colours.get(i, "white"),
                   edgecolor="#777777", linewidth=0.5)
        axis.text(px, py, f"{i}\n{POPULATION[i]:,}", ha="center", va="center", fontsize=7,
                  linespacing=0.95, bbox=box, zorder=2, clip_on=True)
    xs, ys = zip(*POSITION.values())
    left, right, top, bottom = view or (min(xs), max(xs), min(ys), max(ys))
    mx, my = 0.05 * (right - left), 0.04 * (bottom - top)
    axis.set_xlim(left - mx, right + mx)
    axis.set_ylim(bottom + my, top - my)
    axis.axis("off")


def save_map():
    figure, axis = plt.subplots(figsize=MAP_SIZE)
    draw(axis, {}, None)
    figure.tight_layout(pad=0.2)
    figure.savefig(f"{FILE}_map.pdf")
    figure.savefig(f"{FILE}_map.png", dpi=300)


def save_result(panels):
    figure, axes = plt.subplots(*RESULT_GRID, figsize=RESULT_SIZE, squeeze=False)
    for axis, (title, parts) in zip(axes.flat, panels):
        colours = {i: COLOURS[c] for c, members in parts.items() for i in members}
        draw(axis, colours, RESULT_VIEW)
        axis.set_title(title, fontsize=11)
    marks = [plt.Line2D([], [], marker="s", linestyle="", markersize=9, label=text,
                        markerfacecolor=COLOURS[c], markeredgecolor="#777777")
             for c, text in LEGEND.items()]
    figure.legend(handles=marks, loc="lower center", ncol=len(marks), frameon=False, fontsize=10)
    figure.tight_layout(pad=0.4, rect=(0, 0.05, 1, 1))
    figure.savefig(f"{FILE}_result.pdf")
    figure.savefig(f"{FILE}_result.png", dpi=300)


def main():
    print(f"{NAME}: {GROUPS} groups, each from {LOWER:,} to {UPPER:,}")
    print(f"Counties: {len(POPULATION)}, lines: {len(LINES)}, people: {total(POPULATION):,}")
    groups = find_groups(ROOTS, [])
    panels = PANELS
    if groups is None:
        print(f"Groups for {', '.join(ROOTS)}: impossible")
    else:
        rest = set(POPULATION).difference(*groups)
        groups += [set(c) for c in nx.connected_components(G.subgraph(rest))]
        print("Groups found:")
        for g in groups:
            print(f"  {total(g):,}  {', '.join(i for i in POPULATION if i in g)}")
        panels = [("", dict(zip(LEGEND, groups)))]
    choices = list_choices(ROOTS[0])
    print(f"Possible groups for {ROOTS[0]}: {len(choices)}")
    for g in choices:
        print(f"  {total(g):,}  {', '.join(i for i in POPULATION if i in g)}")
    save_map()
    save_result(panels)
    plt.show()


main()