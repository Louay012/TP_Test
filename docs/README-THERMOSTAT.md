# TP Thermostat

> **Guide complet pour l'oral :** [README.md](README.md) — vocabulaire de
> couverture, GACC, CFG et questions probables.

## Objectif

Ce TP applique les critères **GACC** et la **couverture des chemins du CFG** à
la méthode `Thermostat.turnHeaterOn(ProgrammedSettings)`.

L'implémentation est dans [Thermostat.java](../src/main/java/tn/fst/tp/Thermostat.java).

## Prédicat testé

Le prédicat utilisé par la méthode est :

```text
P = (a OR (b AND c)) AND d

a = curTemp < dTemp - thresholdDiff
b = override
c = curTemp < overTemp - thresholdDiff
d = timeSinceLastRun > minLag
```

Il correspond au test :

```java
if ((a || (b && c)) && d)
```

Les conditions de détermination calculées par Z3 sont :

```text
p_a = d AND NOT(b AND c)
p_b = d AND NOT(a) AND c
p_c = d AND NOT(a) AND b
p_d = a OR (b AND c)
```

## Graphe de contrôle (CFG)

| Nœud | Instruction |
|---:|---|
| 1 | `dTemp = getSetting(); if (P)` |
| 2 | `timeNeeded = abs(dTemp - curTemp)` |
| 3 | `if (override)` |
| 4 | `timeNeeded = abs(overTemp - curTemp)` |
| 5 | `setRunTime(...); setHeaterOn(true); return true` |
| 6 | `setRunTime(0); setHeaterOn(false); return false` |
| S | sortie |

Les trois chemins possibles sont :

```text
p1 = 1 -> 2 -> 3 -> 4 -> 5 -> S   (chauffage actif avec override)
p2 = 1 -> 2 -> 3 -> 5 -> S        (chauffage actif sans override)
p3 = 1 -> 6 -> S                  (chauffage inactif)
```

## Génération SMT

Le script [smt.py](../src/test/java/tn/fst/tp/smt.py) utilise Z3 via Python
pour :

- calculer et vérifier les conditions de détermination GACC ;
- vérifier que chaque paire GACC est satisfiable ;
- énumérer les paires de lignes du tableau de vérité ;
- rechercher un jeu minimal couvrant GACC et les trois chemins du CFG ;
- convertir les valeurs booléennes en valeurs Java concrètes ;
- vérifier que les 8 arcs du CFG sont atteints.

## Jeu de tests GACC

Le jeu minimal trouvé par Z3 contient 5 tests :

| Ligne | dTemp | override | overTemp | temps écoulé | Chauffage | runTime |
|---:|---:|---|---:|---:|---|---:|
| 4 | 60 | false | 63 | 11 | false | 0 |
| 6 | 60 | true | 60 | 11 | false | 0 |
| 7 | 60 | true | 63 | 10 | false | 0 |
| 8 | 60 | true | 63 | 11 | true | 3 |
| 10 | 63 | false | 60 | 11 | true | 3 |

Ces cas sont implémentés dans
[ThermostatSmtTest.java](../src/test/java/tn/fst/tp/ThermostatSmtTest.java).
Le test vérifie les trois sorties de la méthode :

- la valeur de retour de `turnHeaterOn` ;
- `getHeaterOn()` ;
- `getRunTime()`.

Deux tests de limites strictes ont été ajoutés :

- `curTemp == dTemp - thresholdDiff` ne déclenche pas le chauffage ;
- `timeSinceLastRun == minLag` ne déclenche pas le chauffage.

Un test de régression vérifie aussi que `runTime` est remis à `0` lorsque le
chauffage s'éteint : sans cela, une ancienne durée pouvait rester en mémoire.

## Verdict

- 8 tests Thermostat exécutés ;
- 0 échec ;
- 0 erreur ;
- 100 % des instructions, branches et lignes de `Thermostat` couvertes.

## Installer Z3 pour Python

Depuis PowerShell :

```powershell
py -m pip install z3-solver
```

## Exécuter l'analyse SMT

Depuis le dossier `tp` :

```powershell
py src/test/java/tn/fst/tp/smt.py
```

Le script affiche :

- les conditions de détermination GACC ;
- les tests satisfaisables ;
- les paires GACC ;
- les chemins CFG ;
- le jeu minimal ;
- les entrées concrètes ;
- la vérification finale.

Il crée aussi `cfg.dot` dans le dossier courant. Si Graphviz est installé, il
crée également `cfg.png`.

## Exécuter les tests JUnit

Commande cible :

```powershell
.\mvnw.cmd clean test -Dtest=ThermostatSmtTest
```

Pour exécuter les tests du TP et afficher le résumé de couverture :

```powershell
.\coverage.ps1
```

Le script lance `ArrayOperationsTest`, `NumZeroTest` et `ThermostatSmtTest`,
puis lit `target/site/jacoco/jacoco.csv`.

## Environnement Java

Le fichier `pom.xml` utilise Java 21, compatible avec l'environnement actuel :

```text
JAVA_HOME=C:\Program Files\Java\jdk-21
```

Si Maven utilise une autre installation Java, définir `JAVA_HOME` vers JDK 21
avant l'exécution :

```powershell
$env:JAVA_HOME = 'C:\Program Files\Java\jdk-21'
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
java -version
.\mvnw.cmd clean test -Dtest=ThermostatSmtTest
```
