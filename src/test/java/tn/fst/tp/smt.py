"""GACC tests for Thermostat.turnHeaterOn, generated with Z3.

Java predicate:   p = (c1 or (c2 and c3)) and c4

For each major clause A, we ask Z3 for two tests:
    test 1:  A is True   and p is True
    test 2:  A is False  and p is False
In BOTH tests, A must determine p (changing only A would change p).
The other clauses may differ between the two tests (allowed by GACC).
"""
from z3 import And, Bool, BoolVal, Int, Not,Xor, Or, Solver, is_true, sat

NAMES = ("c1", "c2", "c3", "c4")


# 1. The predicate
def predicate(c):
    return And(Or(c["c1"], And(c["c2"], c["c3"])), c["c4"])


# 2. "A determines p": p with A=True differs from p with A=False
def determines(c, major):
    p_true = predicate({**c, major: BoolVal(True)})
    p_false = predicate({**c, major: BoolVal(False)})
    return Xor(p_true, p_false)


# 3. Find ONE test where the major clause has the wanted value
def find_test(major, wanted):
    # unknowns that Z3 must choose
    curTemp, dTemp, overTemp = Int("curTemp"), Int("dTemp"), Int("overTemp")
    thresholdDiff, minLag = Int("thresholdDiff"), Int("minLag")
    timeSinceLastRun = Int("timeSinceLastRun")
    override = Bool("override")

    # the four clauses, as written in Java
    c = {
        "c1": curTemp < dTemp - thresholdDiff,
        "c2": override,
        "c3": curTemp < overTemp - thresholdDiff,
        "c4": timeSinceLastRun > minLag,
    }

    s = Solver()
    # fixed thermostat settings, so the examples are easy to read
    s.add(curTemp == 60, thresholdDiff == 2, minLag == 10)
    s.add(curTemp >= 0, curTemp <= 120)
    s.add(thresholdDiff >= 0, thresholdDiff <= 10)
    s.add(minLag >= 0, minLag <= 30)
    # realistic ranges
    s.add(dTemp >= 40, dTemp <= 90)
    s.add(overTemp >= 40, overTemp <= 90)
    s.add(timeSinceLastRun >= 0, timeSinceLastRun <= 60)
    # realistic ranges
    s.add(dTemp >= 40, dTemp <= 90)
    s.add(overTemp >= 40, overTemp <= 90)
    s.add(timeSinceLastRun >= 0, timeSinceLastRun <= 60)
    # GACC conditions
    s.add(c[major] == wanted)          # value of the major clause
    s.add(predicate(c) == wanted)      # value of p
    s.add(determines(c, major))        # the major clause determines p

    if s.check() != sat:
        raise RuntimeError(f"No test exists for {major} = {wanted}")
    m = s.model()

    def value(expr):
        return m.eval(expr, model_completion=True)

    return {
        "clauses": {n: is_true(value(c[n])) for n in NAMES},
        "p": is_true(value(predicate(c))),
        "inputs": {
            "dTemp": value(dTemp).as_long(),
            "override": is_true(value(override)),
            "overTemp": value(overTemp).as_long(),
            "timeSinceLastRun": value(timeSinceLastRun).as_long(),
        },
    }


# 4. Two tests for each clause
def main():
    print("Fixed: curTemp=60, thresholdDiff=2, minLag=10")
    for major in NAMES:
        print(f"\nMajor clause {major}")
        for wanted in (True, False):
            t = find_test(major, wanted)
            bits = " ".join(f"{n}={'T' if v else 'F'}" for n, v in t["clauses"].items())
            print(f"  {bits}  ->  p={'T' if t['p'] else 'F'}")
            print("  inputs: " + ", ".join(f"{k}={v}" for k, v in t["inputs"].items()))


if __name__ == "__main__":
    main()