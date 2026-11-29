# SMT-based test generation with Z3

Z3 is used **at design time**, not at test runtime. The JUnit suite has no Z3
dependency: the solver generates and checks the test cases, then the cases are
copied into ordinary JUnit tests.

For the defense-oriented coverage guide (in French), see
[README.md](README.md).

## Scripts

| Script | Purpose |
|---|---|
| `tp/src/test/java/tn/fst/tp/smt.py` | Thermostat: GACC determination conditions and concrete witness values. |
| `graph_coverage_smt.py` | `numZero`: path conditions and a witness input for each CFG path. |

## Installing Z3

The Python bindings are enough for both scripts:

```powershell
py -m pip install z3-solver
```

Check the installation:

```powershell
py -c "import z3; print(z3.get_version_string())"
```

## Thermostat: GACC and CFG

From the `tp` directory:

```powershell
py src/test/java/tn/fst/tp/smt.py
```

The script prints one `true` witness and one `false` witness for each clause
`c1`, `c2`, `c3` and `c4`. It reports the clause values, the predicate value
and concrete values for `dTemp`, `override`, `overTemp` and
`timeSinceLastRun`.

The script fixes `curTemp=60`, `thresholdDiff=2` and `minLag=10`, matching
`ThermostatSmtTest`. Its generated witnesses demonstrate GACC pair
satisfiability. The five selected JUnit rows are the project's chosen minimal
test set and can also cover the three Thermostat CFG paths.

## NumZero: path witnesses

From the repository root:

```powershell
py graph_coverage_smt.py
```

The script uses the same CFG numbering as `NumZeroTest`:

```text
1: if (x == null)       8: throw new NullPointerException()
2: count = 0            3: i < x.length
4: x[i] == 0            5: count++
6: i++                  7: return count
```

It prints a witness for:

- the `null` path;
- the empty array;
- one zero;
- one non-zero;
- two zeros;
- a zero followed by a non-zero.

For each witness it also prints the expected number of zeros and checks it
against the generated array.

## Why not use Z3 inside Maven?

The Java Z3 bindings are not published on Maven Central and require a native
library. Using the SMT-LIB front-end from Python keeps the Maven build simple:
the tests are deterministic, fast and portable, while the solver is still used
to design and verify the cases.

## Coverage

After the tests, JaCoCo writes `tp/target/site/jacoco/index.html`. To print a
short summary in the terminal, run from `tp`:

```powershell
.\coverage.ps1
```

The report covers `ArrayOperations` and `Thermostat`.
