# Redistricting Puzzles: Maine, Oregon and South Carolina

This repository contains the Python code for three redistricting puzzles set by Professor Austin Buchanan of Oklahoma State University. The question is the same for each state: can its counties be divided into a fixed number of districts that are connected and have nearly equal populations?

## Rules

1. Every county belongs to exactly one district.
2. The population of each district must be between a lower limit and an upper limit.
3. Every district must be connected. In the maps, a line means that two counties touch.

## Results

| State | Counties | Lines | Districts | Lower limit | Upper limit | Answer |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Maine | 16 | 34 | 2 | 660,860 | 667,501 | Exactly one solution |
| Oregon | 36 | 81 | 5 | 762,384 | 770,045 | Impossible |
| South Carolina | 46 | 109 | 7 | 657,463 | 664,070 | Impossible |

**Maine.** The only valid division has districts of 666,284 and 662,077 people.

![The solution for Maine](maine_result.png)

**Oregon.** The largest county, O36, has 735,334 people. Its district is either too small or too big, whichever neighbours are added.

![Why Oregon is impossible](oregon_result.png)

**South Carolina.** The two large counties S43 and S40 need separate districts. There are only four possible districts for S43, and each one leaves S40 without a valid district. The first choice is shown here.

![The first choice for South Carolina](south_carolina_result_1.png)

## Files

| File | Purpose |
| :--- | :--- |
| `maine.py` | Solves the Maine puzzle and draws its figures |
| `oregon.py` | Solves the Oregon puzzle and draws its figures |
| `south_carolina.py` | Solves the South Carolina puzzle and draws its figures |

The three programs have the same structure. Only the data at the beginning is different.

## How to run

Install the packages:

```
pip install gurobipy networkx matplotlib
```

Run any of the programs:

```
python maine.py
python oregon.py
python south_carolina.py
```

In Google Colab, run `!pip install gurobipy` in the first cell and paste one program into the next cell.

The free licence included with `gurobipy` is large enough for these puzzles. Maine and Oregon take a few seconds, and South Carolina takes less than a minute.

## Figures

| File | Content |
| :--- | :--- |
| `maine_problem.png` | The Maine puzzle, drawn again with short labels |
| `maine_result.png` | The two districts of Maine |
| `oregon_problem.png` | The Oregon puzzle, drawn again with short labels |
| `oregon_result.png` | Why the largest county, O36, cannot reach the correct population |
| `south_carolina_problem.png` | The South Carolina puzzle, drawn again with short labels |
| `south_carolina_result_1.png` to `south_carolina_result_4.png` | The four choices for S43 |

Each program prints its answer and saves its figures as PDF and PNG files in the current folder. Some figures were renamed for this repository:

| Name saved by the program | Name in this repository |
| :--- | :--- |
| `maine_map.png` | `maine_problem.png` |
| `maine_result_1.png` | `maine_result.png` |
| `oregon_map.png` | `oregon_problem.png` |
| `oregon_result_1.png` | `oregon_result.png` |
| `south_carolina_map.png` | `south_carolina_problem.png` |

The four South Carolina result figures keep the same names.

The figures use Times New Roman. If this font is not installed, a similar font is used.

## Method

1. Choose one or two very large counties as roots.
2. Ask Gurobi for a district of the correct population around each root.
3. Check whether the districts are connected and whether any unused counties are trapped.
4. If something is wrong, add a constraint that forbids it and solve again.
5. Stop when the districts are valid or when Gurobi proves that they cannot exist.

If the districts around the roots cannot exist, then the full map cannot exist either.

## Credits

The puzzles were created by Professor Austin Buchanan. The county connections were compared with the [County Adjacency File](https://www2.census.gov/geo/docs/reference/county_adjacency.txt) of the U.S. Census Bureau.
