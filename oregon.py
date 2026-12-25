import math
import gurobipy as gp
from gurobipy import GRB
import networkx as nx
import matplotlib.pyplot as plt

NAME = "Oregon"
FILE = "oregon"
GROUPS = 5
LOWER = 762384
UPPER = 770045
ROOTS = ["O36"]

POPULATION = {"O1": 82713, "O2": 203206, "O3": 22364, "O4": 63043, "O5": 66380, "O6": 7895, "O7": 31313,
    "O8": 7422, "O9": 16134, "O10": 107667, "O11": 157733, "O12": 351715, "O13": 7008,
    "O14": 25748, "O15": 7445, "O16": 46034, "O17": 20978, "O18": 75889, "O19": 116672,
    "O20": 85579, "O21": 11173, "O22": 21720, "O23": 1441, "O24": 25250, "O25": 75403,
    "O26": 1871, "O27": 315335, "O28": 99193, "O29": 25213, "O30": 1765, "O31": 375992,
    "O32": 529710, "O33": 37039, "O34": 49351, "O35": 22346, "O36": 735334}

LINES = [("O1", "O2"), ("O1", "O3"), ("O1", "O10"), ("O2", "O5"), ("O2", "O10"), ("O3", "O4"),
    ("O3", "O10"), ("O4", "O10"), ("O5", "O6"), ("O5", "O10"), ("O5", "O11"), ("O5", "O12"),
    ("O6", "O8"), ("O6", "O11"), ("O7", "O8"), ("O7", "O9"), ("O7", "O15"), ("O8", "O11"),
    ("O8", "O15"), ("O8", "O17"), ("O9", "O13"), ("O9", "O14"), ("O9", "O15"), ("O10",
    "O12"), ("O11", "O12"), ("O11", "O17"), ("O11", "O19"), ("O11", "O22"), ("O12", "O16"),
    ("O12", "O19"), ("O12", "O20"), ("O13", "O14"), ("O13", "O18"), ("O14", "O15"), ("O14",
    "O18"), ("O15", "O17"), ("O15", "O18"), ("O15", "O21"), ("O15", "O23"), ("O16", "O20"),
    ("O16", "O24"), ("O16", "O25"), ("O17", "O22"), ("O17", "O23"), ("O18", "O21"), ("O19",
    "O20"), ("O19", "O22"), ("O19", "O25"), ("O19", "O27"), ("O20", "O25"), ("O21", "O23"),
    ("O21", "O26"), ("O22", "O23"), ("O22", "O27"), ("O22", "O29"), ("O23", "O26"), ("O23",
    "O29"), ("O24", "O25"), ("O24", "O28"), ("O24", "O32"), ("O24", "O33"), ("O25", "O27"),
    ("O25", "O28"), ("O26", "O29"), ("O26", "O30"), ("O27", "O28"), ("O27", "O29"), ("O27",
    "O31"), ("O28", "O31"), ("O28", "O32"), ("O29", "O30"), ("O29", "O31"), ("O29", "O35"),
    ("O31", "O32"), ("O31", "O35"), ("O31", "O36"), ("O32", "O34"), ("O32", "O36"), ("O33",
    "O34"), ("O34", "O36"), ("O35", "O36")]

POSITION = {"O1": (390, 194), "O2": (518, 230), "O3": (206, 240), "O4": (93, 412), "O5": (671, 444),
    "O6": (956, 527), "O7": (1532, 610), "O8": (1254, 637), "O9": (1735, 626), "O10": (224,
    678), "O11": (916, 696), "O12": (584, 696), "O13": (1915, 709), "O14": (1684, 740),
    "O15": (1548, 772), "O16": (290, 795), "O17": (1222, 809), "O18": (1748, 850), "O19":
    (746, 942), "O20": (566, 946), "O21": (1542, 983), "O22": (1006, 999), "O23": (1315,
    1022), "O24": (282, 1100), "O25": (547, 1162), "O26": (1342, 1194), "O27": (786, 1229),
    "O28": (584, 1290), "O29": (1070, 1295), "O30": (1256, 1311), "O31": (774, 1396), "O32":
    (528, 1399), "O33": (348, 1428), "O34": (484, 1513), "O35": (875, 1513), "O36": (693,
    1545)}

MAP_SIZE = (6.4, 5.9)
RESULT_SIZE = (6.4, 5.9)
RESULT_GRID = (1, 1)
RESULT_VIEW = None
PANELS = [("", {"red": ["O36"], "yellow": ["O35"], "blue": ["O32", "O31", "O34", "O29"]})]
LEGEND = {
    "red": "Largest county",
    "yellow": "Can join, but the total is too small",
    "blue": "Makes the total too big",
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