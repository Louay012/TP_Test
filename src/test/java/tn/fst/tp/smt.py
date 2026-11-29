#!/usr/bin/env python3
"""
Conception de tests pour turnHeaterOn : CFG + GACC avec Z3.

Predicat :  P = ( a v (b ^ c) ) ^ d
    a = curTemp < dTemp - thresholdDiff
    b = override
    c = curTemp < overTemp - thresholdDiff
    d = timeSinceLastRun > minLag

Indication du prof : pour chaque clause majeure x, avec pX = condition de
determination de x :
        x     ^ pX  |=  vrai   (satisfiable)
        non x ^ pX  |=  vrai   (satisfiable)
Un modele m verifie la formule f  (m |= f)  si f s'evalue a vrai sous m.
"""
from itertools import combinations
import shutil
import subprocess

from z3 import (Abs, And, Bool, BoolVal, Ints, Not, Optimize, Or, Solver,
                Xor, is_true, sat, simplify, substitute, unsat)

# ----------------------------------------------------------------------
# 0. Utilitaires
# ----------------------------------------------------------------------
def titre(t):
    print("\n" + "=" * 72 + f"\n{t}\n" + "=" * 72)


def satisfait(m, f):
    """m |= f  : f est vrai dans le modele m."""
    return is_true(m.eval(f, model_completion=True))


def un_modele(f):
    s = Solver()
    s.add(f)
    return s.model() if s.check() == sat else None


def VF(v):
    return "V" if v else "F"


# ----------------------------------------------------------------------
# 1. Predicat et conditions de determination
# ----------------------------------------------------------------------
a, b, c, d = Bool("a"), Bool("b"), Bool("c"), Bool("d")
ORDRE = ["a", "b", "c", "d"]
CL = {"a": a, "b": b, "c": c, "d": d}
P = And(Or(a, And(b, c)), d)


def determination(x):
    """p_x = P[x=V] xor P[x=F]  (x ne figure plus dans p_x)."""
    return simplify(Xor(substitute(P, (x, BoolVal(True))),
                        substitute(P, (x, BoolVal(False)))))


PX = {n: determination(CL[n]) for n in ORDRE}

# Formules simplifiees, equivalentes a PX (la preuve est faite ci-dessous).
FORMULES = {
    "a": And(d, Not(And(b, c))),
    "b": And(d, Not(a), c),
    "c": And(d, Not(a), b),
    "d": Or(a, And(b, c)),
}
for n in ORDRE:
    preuve = Solver()
    preuve.add(Xor(PX[n], FORMULES[n]))
    assert preuve.check() == unsat, f"formule simplifiee incorrecte pour {n}"

titre("1. Predicat et conditions de determination")
print("P =", P)
for n in ORDRE:
    print(f"p_{n} = {FORMULES[n]}  (verifie par Z3)")

# ----------------------------------------------------------------------
# 2. Verification de l'indication du prof :  m |= x ^ p_x  et  m |= non x ^ p_x
# ----------------------------------------------------------------------
titre("2. Indication du prof : (x ^ p_x) et (non x ^ p_x) sont satisfiables")
for n in ORDRE:
    x, px = CL[n], PX[n]
    for etiquette, f in ((f"{n} ^ p_{n}", And(x, px)),
                         (f"non {n} ^ p_{n}", And(Not(x), px))):
        m = un_modele(f)
        if m is None:
            print(f"  {etiquette:12s} INSATISFIABLE -> exigence infaisable")
        else:
            ok = satisfait(m, f)
            vals = " ".join(f"{k}={VF(satisfait(m, CL[k]))}" for k in ORDRE)
            print(f"  {etiquette:12s} m = [{vals}]  P(m)={VF(satisfait(m, P))}"
                  f"   m |= formule : {ok}")

# ----------------------------------------------------------------------
# 3. GACC : enumeration de toutes les paires de tests
# ----------------------------------------------------------------------
def toutes_les_paires(nom):
    """Renvoie l'ensemble des paires (ligne avec x=V, ligne avec x=F)."""
    x, px = CL[nom], PX[nom]
    v1 = {n: Bool(n + "_1") for n in ORDRE}
    v2 = {n: Bool(n + "_2") for n in ORDRE}

    def ren(f, v):
        return substitute(f, *[(CL[n], v[n]) for n in ORDRE])

    s = Solver()
    s.add(ren(x, v1), Not(ren(x, v2)))        # x = V dans t1, x = F dans t2
    s.add(ren(px, v1), ren(px, v2))           # x determine P dans les deux
    paires = set()
    while s.check() == sat:
        m = s.model()
        r1 = tuple(satisfait(m, v1[n]) for n in ORDRE)
        r2 = tuple(satisfait(m, v2[n]) for n in ORDRE)
        paires.add((r1, r2))
        bloc = []
        for n, val in zip(ORDRE, r1):
            bloc.append(Not(v1[n]) if val else v1[n])
        for n, val in zip(ORDRE, r2):
            bloc.append(Not(v2[n]) if val else v2[n])
        s.add(Or(bloc))
    return paires


def num_ligne(r):
    """Numero de ligne dans la table de verite (F=0, V=1, ordre a b c d)."""
    return 1 + sum((1 << (3 - i)) for i, v in enumerate(r) if v)


def eval_P(r):
    A, B, C, D = r
    return (A or (B and C)) and D


PAIRES_GACC = {n: toutes_les_paires(n) for n in ORDRE}

titre("3. Paires de tests GACC (numeros = lignes de la table de verite)")
for n in ORDRE:
    ps = sorted(PAIRES_GACC[n], key=lambda p: (num_ligne(p[0]), num_ligne(p[1])))
    txt = ", ".join(f"({num_ligne(p[0])},{num_ligne(p[1])})" for p in ps)
    print(f"  clause {n} : {len(ps):2d} paire(s)  {txt}")

# ----------------------------------------------------------------------
# 4. CFG
# ----------------------------------------------------------------------
NOEUDS = {
    1: "dTemp = getSetting(); if (P)",
    2: "timeNeeded = abs(dTemp - curTemp)",
    3: "if (override)",
    4: "timeNeeded = abs(overTemp - curTemp)",
    5: "setRunTime; setHeaterOn(true); return true",
    6: "setRunTime(0); setHeaterOn(false); return false",
    "S": "Sortie",
}
ARCS = [(1, 2, "P=V"), (1, 6, "P=F"), (2, 3, ""), (3, 4, "override=V"),
        (3, 5, "override=F"), (4, 5, ""), (5, "S", ""), (6, "S", "")]
SUCC = {}
for u, v, _ in ARCS:
    SUCC.setdefault(u, []).append(v)


def chemins(u=1, prefixe=None):
    prefixe = (prefixe or []) + [u]
    if u == "S":
        return [prefixe]
    out = []
    for v in SUCC[u]:
        out += chemins(v, prefixe)
    return out


CHEMINS = chemins()


def nom_chemin(ch):
    if 4 in ch:
        return "p1"
    if 5 in ch:
        return "p2"
    return "p3"


NOMS_CH = {tuple(ch): nom_chemin(ch) for ch in CHEMINS}

titre("4. CFG")
print("Noeuds :")
for k, v in NOEUDS.items():
    print(f"  {k} : {v}")
print("Arcs :", [(u, v) for u, v, _ in ARCS])
print("Chemins (pas de boucle -> chemins premiers = chemins maximaux) :")
for ch in CHEMINS:
    print(f"  {NOMS_CH[tuple(ch)]} = {ch}")

# Faisabilite de chaque chemin avec Z3 (condition de chemin sur P et b)
COND_CH = {"p1": And(P, b), "p2": And(P, Not(b)), "p3": Not(P)}
print("\nFaisabilite (m |= condition de chemin) :")
for nom, cond in COND_CH.items():
    m = un_modele(cond)
    print(f"  {nom} : condition = {cond}  ->",
          "faisable" if m is not None and satisfait(m, cond) else "INFAISABLE")

# Fichier DOT (optionnel : rendu PNG si graphviz est installe)
dot = ["digraph CFG {", "  rankdir=TB; node [shape=box];"]
for k, v in NOEUDS.items():
    dot.append(f'  "{k}" [label="{k}: {v}"];')
for u, v, lab in ARCS:
    dot.append(f'  "{u}" -> "{v}" [label="{lab}"];')
dot.append("}")
with open("cfg.dot", "w") as f:
    f.write("\n".join(dot))
if shutil.which("dot"):
    subprocess.run(["dot", "-Tpng", "cfg.dot", "-o", "cfg.png"], check=False)
    print("\nFichiers : cfg.dot et cfg.png")
else:
    print("\nFichier : cfg.dot  (graphviz absent : pas de PNG)")


def chemin_du_test(r):
    """Chemin CFG parcouru par un test donne par ses valeurs (a,b,c,d)."""
    A, B, C, D = r
    if not eval_P(r):
        return "p3"
    return "p1" if B else "p2"


def arcs_du_test(r):
    """Arcs du CFG traverses par un test donne par ses valeurs (a,b,c,d)."""
    A, B, C, D = r
    if not eval_P(r):
        return {(1, 6), (6, "S")}

    arcs = {(1, 2), (2, 3)}
    if B:
        arcs.update({(3, 4), (4, 5)})
    else:
        arcs.add((3, 5))
    arcs.add((5, "S"))
    return arcs


# ----------------------------------------------------------------------
# 5. Jeu de tests minimal : GACC + couverture des 3 chemins du CFG
# ----------------------------------------------------------------------
TOUTES_LIGNES = [tuple(bool((i >> (3 - j)) & 1) for j in range(4))
                 for i in range(16)]


def couvre(lignes):
    S = set(lignes)
    return all(any(p[0] in S and p[1] in S for p in PAIRES_GACC[n])
               for n in ORDRE)


def jeu_minimal(avec_cfg):
    for k in range(1, 17):
        for combo in combinations(TOUTES_LIGNES, k):
            if not couvre(combo):
                continue
            if avec_cfg and {chemin_du_test(r) for r in combo} != {"p1", "p2", "p3"}:
                continue
            return list(combo)


titre("5. Jeu de tests minimal GACC (recherche exhaustive)")
JEU_GACC = jeu_minimal(avec_cfg=True)
print(f"GACC (+ 3 chemins CFG) : {len(JEU_GACC)} tests -> lignes "
      f"{sorted(num_ligne(r) for r in JEU_GACC)}")
print("\nLe jeu GACC est utilise par ThermostatSmtTest.")

# ----------------------------------------------------------------------
# 6. Valeurs concretes avec Z3 sur les vraies expressions Java
# ----------------------------------------------------------------------
CUR_TEMP, THRESHOLD, MIN_LAG = 60, 2, 10
dTemp, overTemp, tsl = Ints("dTemp overTemp timeSinceLastRun")
override = Bool("override")

A_ = CUR_TEMP < dTemp - THRESHOLD
B_ = override
C_ = CUR_TEMP < overTemp - THRESHOLD
D_ = tsl > MIN_LAG


def entrees_concretes(r):
    """Valeurs concretes les plus proches du scenario de base (60, 60, 10)."""
    opt = Optimize()
    for v in (dTemp, overTemp, tsl):
        opt.add(v >= 0, v <= 120)
    for expr, val in zip((A_, B_, C_, D_), r):
        opt.add(expr if val else Not(expr))
    opt.minimize(Abs(dTemp - CUR_TEMP) + Abs(overTemp - CUR_TEMP)
                 + Abs(tsl - MIN_LAG))
    assert opt.check() == sat
    m = opt.model()
    return (m[dTemp].as_long(), is_true(m.eval(override, model_completion=True)),
            m[overTemp].as_long(), m[tsl].as_long())


def turn_heater_on(d_temp, ovr, over_temp, t_last):
    """Reproduction Python de la methode Java (oracle de test)."""
    if (((CUR_TEMP < d_temp - THRESHOLD) or
         (ovr and CUR_TEMP < over_temp - THRESHOLD)) and t_last > MIN_LAG):
        t = abs(d_temp - CUR_TEMP)
        if ovr:
            t = abs(over_temp - CUR_TEMP)
        return True, t
    return False, 0


def tableau(jeu, titre_jeu):
    print(f"\n{titre_jeu}")
    print("Test | ligne | a b c d | dTemp override overTemp tsl | P | retour | "
          "runTime | chemin")
    couverts_arcs = set()
    for i, r in enumerate(sorted(jeu, key=num_ligne), 1):
        dt, ov, ot, tl = entrees_concretes(r)
        ret, rt = turn_heater_on(dt, ov, ot, tl)
        assert ret == eval_P(r), "incoherence entre P et la methode"
        ch = chemin_du_test(r)
        couverts_arcs |= arcs_du_test(r)
        print(f" T{i}  |  {num_ligne(r):2d}   | {' '.join(VF(v) for v in r)} |"
              f" {dt:5d} {str(ov):8s} {ot:8d} {tl:3d} | {VF(eval_P(r))} |"
              f" {str(ret):6s} | {str(rt):7s} | {ch}")
    tous = {(u, v) for u, v, _ in ARCS}
    print(f"Arcs couverts : {len(couverts_arcs)}/{len(tous)}",
          "(couverture des arcs atteinte)" if couverts_arcs == tous else "")


titre("6. Tests concrets (curTemp=60, thresholdDiff=2, minLag=10)")
tableau(JEU_GACC, "Jeu GACC")

# ----------------------------------------------------------------------
# 7. Verification finale : chaque paire GACC du jeu est bien valide
# ----------------------------------------------------------------------
titre("7. Verification finale du jeu GACC par Z3")
jeu_gacc = set(JEU_GACC)
for n in ORDRE:
    x, px = CL[n], PX[n]
    paires_triees = sorted(PAIRES_GACC[n],
                           key=lambda p: (num_ligne(p[0]), num_ligne(p[1])))
    pr = next(p for p in paires_triees if p[0] in jeu_gacc and p[1] in jeu_gacc)
    verifs = []
    for r, voulu in ((pr[0], True), (pr[1], False)):
        m = Solver()
        m.add(*[CL[k] == BoolVal(v) for k, v in zip(ORDRE, r)])
        assert m.check() == sat
        mod = m.model()
        verifs.append(satisfait(mod, And(x if voulu else Not(x), px)))
    print(f"  clause {n} : paire ({num_ligne(pr[0])},{num_ligne(pr[1])})"
          f"  m1 |= {n}^p_{n} : {verifs[0]}  m2 |= non {n}^p_{n} : {verifs[1]}"
          f"  P(m1)={eval_P(pr[0])} P(m2)={eval_P(pr[1])}")
