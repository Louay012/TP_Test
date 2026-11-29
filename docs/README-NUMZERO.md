# TP NumZero

> **Guide complet pour l'oral :** [README.md](README.md) — vocabulaire de
> couverture, CFG, NC/EC/EPC/PPC et questions probables.

## Objectif

Ce TP teste la méthode `ArrayOperations.numZero(int[] x)` :

- retourne le nombre de valeurs égales à `0` ;
- retourne `0` pour un tableau vide ;
- lance `NullPointerException` lorsque le tableau est `null`.

Le code est dans [ArrayOperations.java](../src/main/java/tn/fst/tp/ArrayOperations.java).

## Graphe de contrôle (CFG)

| Nœud | Instruction |
|---:|---|
| 1 | `if (x == null)` |
| 2 | `count = 0` |
| 3 | condition de boucle `i < x.length` |
| 4 | `if (x[i] == 0)` |
| 5 | `count++` |
| 6 | `i++` |
| 7 | `return count` |
| 8 | `throw new NullPointerException()` |

Ce sont les numéros utilisés dans les commentaires de
[NumZeroTest.java](../src/test/java/tn/fst/tp/NumZeroTest.java).

## Tests disponibles

Les tests de couverture sont dans
[NumZeroTest.java](../src/test/java/tn/fst/tp/NumZeroTest.java).
Les quatre méthodes sont actives et couvrent :

1. **Node Coverage (NC)** : `null` et `0`.
2. **Edge Coverage (EC)** : `null`, `0` et `5`.
3. **Edge-Pair Coverage** : `null`, `[]`, `0` et `5,7`.
4. **Prime-Path Coverage** : les mêmes cas, plus `5,0` et `5,0,0`.

Cela représente 15 cas paramétrés. Les tests de constructeurs dans
[ArrayOperationsTest.java](../src/test/java/tn/fst/tp/ArrayOperationsTest.java)
restent actifs (3 tests).

## Lancement

Depuis le dossier `tp` :

```powershell
.\mvnw.cmd test
```

Pour exécuter uniquement les tests NumZero :

```powershell
.\mvnw.cmd clean test -Dtest=NumZeroTest
```

Pour exécuter les tests du TP et afficher directement le résumé de couverture :

```powershell
.\coverage.ps1
```

Le script lance `ArrayOperationsTest`, `NumZeroTest` et `ThermostatSmtTest`,
puis lit `target/site/jacoco/jacoco.csv`.

## Résultats de couverture

Après `.\mvnw.cmd test`, le rapport JaCoCo est généré dans
`target/site/jacoco/index.html`.

| Classe | Instructions | Branches | Lignes |
|---|---:|---:|---:|
| `ArrayOperations` | 100 % (37/37) | 100 % (6/6) | 100 % (13/13) |

Ces chiffres incluent les constructeurs et `getArray()`, couverts par
`ArrayOperationsTest`.

## Génération SMT des entrées

Le script [graph_coverage_smt.py](../../graph_coverage_smt.py) utilise Z3 pour
générer une entrée concrète par chemin du CFG :

- `null` ;
- tableau vide ;
- un zéro ;
- un non-zéro ;
- deux zéros ;
- un zéro suivi d'un non-zéro.

Depuis le dossier `tp` :

```powershell
py ..\graph_coverage_smt.py
```

Depuis la racine du dépôt :

```powershell
py graph_coverage_smt.py
```

Le script affiche aussi la condition de chemin et vérifie que le nombre de
zéros attendu correspond bien au tableau généré.

## Point d'attention

Le traitement de `null` est un cas à part, et la condition de boucle doit être
évaluée même lorsque le tableau est vide. Les tests `[]` et `5,7` sont donc
nécessaires pour couvrir les deux sorties de boucle (tableau vide et sortie
après une itération).
