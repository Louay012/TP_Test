# pip install z3-solver
"""
SMT generation of test inputs for ArrayOperations.numZero.

CFG nodes (same numbering as NumZeroTest):
  1: if (x == null)       8: throw new NullPointerException()
  2: count = 0            3: i < x.length
  4: x[i] == 0            5: count++
  6: i++                  7: return count

Each requirement below is a path of the CFG.  Z3 builds its path condition
and returns a concrete input (and the expected number of zeros).
"""
from z3 import And, Bool, If, Int, IntVal, Not, Solver, is_true, sat, simplify

MAX_LEN = 3

# ---- Symbolic inputs -------------------------------------------------
is_null = Bool("is_null")
length = Int("length")
x = [Int(f"x{i}") for i in range(MAX_LEN)]

# ---- Symbolic result of the method (loop unrolled) -------------------
count = IntVal(0)
for i in range(MAX_LEN):
    count = If(And(i < length, x[i] == 0), count + 1, count)


# ---- Build the path condition from a list of CFG nodes --------------
def path_condition(path):
    conds = []
    i = 0
    for a, b in zip(path, path[1:]):
        if (a, b) == (1, 8):
            conds.append(is_null)
        elif (a, b) == (1, 2):
            conds.append(Not(is_null))
        elif (a, b) == (3, 4):
            conds.append(i < length)        # enter the loop
        elif (a, b) == (3, 7):
            conds.append(Not(i < length))   # exit the loop
        elif (a, b) == (4, 5):
            conds.append(x[i] == 0)
        elif (a, b) == (4, 6):
            conds.append(x[i] != 0)
        elif (a, b) in ((2, 3), (5, 6)):
            pass                            # straight-line edge
        elif (a, b) == (6, 3):
            i += 1                          # i++
        else:
            raise ValueError(f"Unknown CFG edge {a} -> {b}")
    return conds


# ---- Test requirements ----------------------------------------------
requirements = {
    "TR1 (null)":              [1, 8],
    "TR2 (empty)":             [1, 2, 3, 7],
    "TR3 (one zero)":          [1, 2, 3, 4, 5, 6, 3, 7],
    "TR4 (one non-zero)":      [1, 2, 3, 4, 6, 3, 7],
    "TR5 (two zeros)":         [1, 2, 3, 4, 5, 6, 3, 4, 5, 6, 3, 7],
    "TR6 (zero then non-zero)": [1, 2, 3, 4, 5, 6, 3, 4, 6, 3, 7],
}

# ---- Solve each requirement -----------------------------------------
for name, path in requirements.items():
    conds = path_condition(path)
    solver = Solver()
    solver.add(length >= 0, length <= MAX_LEN)  # well-formed input
    solver.add(*conds)

    print(f"{name}: path = {' -> '.join(map(str, path))}")
    print("   path condition:", simplify(And(*conds)))

    if solver.check() == sat:
        model = solver.model()
        if is_true(model.eval(is_null, model_completion=True)):
            print("   input    = null")
            print("   expected = NullPointerException\n")
        else:
            n = model.eval(length, model_completion=True).as_long()
            arr = [model.eval(x[k], model_completion=True).as_long()
                   for k in range(n)]
            expected = model.eval(count, model_completion=True).as_long()
            actual = sum(1 for value in arr if value == 0)
            assert actual == expected, "the model and the oracle disagree"
            print(f"   input    = {arr}")
            print(f"   expected = {expected}\n")
    else:
        print("   UNSAT -> infeasible path\n")
