# Guide de couverture — TP NumZero et Thermostat

## But de ce document

Ce document explique **pas à pas** comment les tests couvrent le code. Il est
pensé pour l'oral : on y trouve le graphe de contrôle (CFG), les critères de
couverture, les chemins parcourus par chaque test, et les réponses aux
questions les plus probables.

Les détails propres à chaque TP restent dans :

- [README-NUMZERO.md](README-NUMZERO.md)
- [README-THERMOSTAT.md](README-THERMOSTAT.md)

## Résumé pour l'oral

| TP | Ce qu'on montre | Résultat |
|---|---|---|
| NumZero | CFG à 8 nœuds, 9 arcs et 11 chemins premiers ; tests NC, EC, EPC et PPC | 15 tests NumZero + 3 tests de constructeur, 100 % JaCoCo |
| Thermostat | Prédicat `P = (a OR (b AND c)) AND d` ; 5 tests GACC minimaux + 3 tests de limite/régression | 8 tests, 100 % JaCoCo |

**Phrase d'introduction possible :** « Pour chaque TP, je pars du graphe de
contrôle, j'énonce le critère de couverture, puis je montre quel test couvre
quel nœud, quel arc ou quel chemin. JaCoCo confirme ensuite la couverture au
niveau bytecode. »

## Plan de présentation (5 minutes)

1. **NumZero** — montrer le code et le CFG, puis dérouler NC → EC → EPC → PPC
   avec le tableau « test → chemin ».
2. **Thermostat** — écrire le prédicat `P`, expliquer la condition `p_x`, puis
   montrer les 5 tests GACC et les 3 chemins du CFG.
3. **JaCoCo** — lancer `.\coverage.ps1` et commenter les 100 %.
4. **Point fort** — expliquer le bug `runTime` et le test de régression.
5. **Conclusion** — les critères de graphe justifient le choix des cas ; JaCoCo
   confirme la couverture au niveau bytecode.

## Sommaire

1. [Vocabulaire de couverture](#1-vocabulaire-de-couverture)
2. [TP NumZero](#2-tp-numzero)
3. [TP Thermostat](#3-tp-thermostat)
4. [Commandes](#4-commandes)
5. [Questions probables du professeur](#5-questions-probables-du-professeur)
6. [Fichiers](#6-fichiers)

---

## 1. Vocabulaire de couverture

| Terme | Nom complet | Définition simple | Ce qu'on vérifie |
|---|---|---|---|
| **CFG** | Control Flow Graph | Graphe de contrôle du programme | Nœuds = instructions/conditions, arcs = enchaînements |
| **NC** | Node Coverage | Couverture des nœuds | Chaque nœud est visité au moins une fois |
| **EC** | Edge Coverage | Couverture des arcs | Chaque arc est traversé au moins une fois |
| **EPC** | Edge-Pair Coverage | Couverture des paires d'arcs | Chaque paire d'arcs consécutifs est traversée |
| **PPC** | Prime-Path Coverage | Couverture des chemins premiers | Chaque chemin premier est traversé |
| **GACC** | General Active Clause Coverage | Couverture des clauses du prédicat | Pour chaque clause `x`, tester `x=V` et `x=F` avec `p_x` vrai |
| **JaCoCo** | — | Outil de couverture bytecode | Instructions, branches et lignes |

**Point important :** JaCoCo et la couverture de graphe ne mesurent pas la même
chose. JaCoCo compte les instructions et les branches du bytecode ; il ne dit
pas si tous les chemins premiers ont été parcourus. Les tableaux ci-dessous
montrent donc explicitement les exigences de graphe, et JaCoCo sert de
confirmation au niveau outil.

---

## 2. TP NumZero

### 2.1 Code et CFG

```java
public int numZero(int[] x) {
    if (x == null) {                      // 1
        throw new NullPointerException(); // 8
    }
    int count = 0;                        // 2
    for (int i = 0; i < x.length; i++) {  // 3 (test), 6 (i++)
        if (x[i] == 0) {                  // 4
            count++;                      // 5
        }
    }
    return count;                         // 7
}
```

```text
                  x == null ?
                   /       \
                oui         non
                 |           |
             throw (8)    count = 0 (2)
                             |
                    i < x.length (3) <-----------+
                      /          \               |
                   oui           non             |
                    |             |              |
              x[i] == 0 (4)    return (7)        |
                /       \                        |
             oui        non                      |
              |          |                       |
        count++ (5)      |                       |
              \          /                       |
               i++ (6) --------------------------+
```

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

| Arc | Condition |
|---|---|
| 1 → 8 | `x == null` |
| 1 → 2 | `x != null` |
| 2 → 3 | toujours |
| 3 → 4 | `i < x.length` |
| 3 → 7 | `i >= x.length` |
| 4 → 5 | `x[i] == 0` |
| 4 → 6 | `x[i] != 0` |
| 5 → 6 | toujours |
| 6 → 3 | après `i++` |

### 2.2 Chemin parcouru par chaque test

| Entrée | Chemin dans le CFG | Ce que le test exerce |
|---|---|---|
| `null` | `1 → 8` | Exception |
| `[]` | `1 → 2 → 3 → 7` | Tableau vide, sortie de boucle |
| `[0]` | `1 → 2 → 3 → 4 → 5 → 6 → 3 → 7` | Un zéro, `count++` |
| `[5]` | `1 → 2 → 3 → 4 → 6 → 3 → 7` | Un non-zéro, branche `x[i] != 0` |
| `[5,7]` | `1 → 2 → 3 → 4 → 6 → 3 → 4 → 6 → 3 → 7` | Deux non-zéros, deux itérations |
| `[5,0]` | `1 → 2 → 3 → 4 → 6 → 3 → 4 → 5 → 6 → 3 → 7` | Non-zéro puis zéro |
| `[5,0,0]` | `1 → 2 → 3 → 4 → 6 → 3 → 4 → 5 → 6 → 3 → 4 → 5 → 6 → 3 → 7` | Plusieurs zéros |

### 2.3 Node Coverage (NC)

**Exigence :** visiter les nœuds 1 à 8.

| Nœud | Test qui le visite |
|---:|---|
| 1, 2, 3, 4, 5, 6, 7 | `[0]` |
| 8 | `null` |

Le jeu `{null, [0]}` suffit : **2 tests, minimal**.

### 2.4 Edge Coverage (EC)

**Exigence :** traverser les 9 arcs.

| Arc | Test qui le traverse |
|---|---|
| 1 → 8 | `null` |
| 1 → 2 | `[0]` |
| 2 → 3 | `[0]` |
| 3 → 4 | `[0]` |
| 3 → 7 | `[0]` (après la boucle) |
| 4 → 5 | `[0]` |
| 4 → 6 | `[5]` |
| 5 → 6 | `[0]` |
| 6 → 3 | `[0]` |

Le jeu `{null, [0], [5]}` suffit : **3 tests**, et aucun des trois ne peut
être retiré. Sans `[5]`, l'arc `4 → 6` n'est jamais traversé.

> Remarque : `{null, [0,5]}` couvrirait aussi les 9 arcs avec 2 tests. On garde
> `[0]` et `[5]` séparés parce qu'ils isolent les deux branches de
> `x[i] == 0`, ce qui rend la démonstration plus lisible.

### 2.5 Edge-Pair Coverage (EPC)

**Exigence :** traverser chaque paire d'arcs consécutifs.

| Paire d'arcs | Test qui la traverse |
|---|---|
| 1 → 2 → 3 | `[]` ou `[0]` |
| 2 → 3 → 7 | `[]` |
| 2 → 3 → 4 | `[0]` |
| 3 → 4 → 5 | `[0]` |
| 4 → 5 → 6 | `[0]` |
| 5 → 6 → 3 | `[0]` |
| 6 → 3 → 7 | `[0]` |
| 3 → 4 → 6 | `[5,7]` |
| 4 → 6 → 3 | `[5,7]` |
| 6 → 3 → 4 | `[5,7]` |

Le jeu `{null, [], [0], [5,7]}` suffit : **4 tests**, et aucun ne peut être
retiré. L'arc `1 → 8` n'a pas de paire car le nœud 8 est terminal.

### 2.6 Prime-Path Coverage (PPC)

Un **chemin premier** est un chemin simple — aucun nœud répété, sauf le
premier et le dernier lorsqu'il s'agit d'un cycle — qui ne peut pas être
prolongé sans répéter un nœud. Les 11 chemins premiers du CFG sont :

| Chemin premier | Test qui le couvre |
|---|---|
| `[1, 8]` | `null` |
| `[1, 2, 3, 7]` | `[]` |
| `[1, 2, 3, 4, 5, 6]` | `[0]` |
| `[1, 2, 3, 4, 6]` | `[5,7]` |
| `[3, 4, 5, 6, 3]` | `[0]` |
| `[4, 5, 6, 3, 4]` | `[5,0,0]` |
| `[5, 6, 3, 4, 5]` | `[5,0,0]` |
| `[6, 3, 4, 5, 6]` | `[5,0,0]` |
| `[3, 4, 6, 3]` | `[5,7]` |
| `[4, 6, 3, 4]` | `[5,7]` |
| `[6, 3, 4, 6]` | `[5,7]` |

Le jeu de test PPC contient `null`, `[]`, `[0]`, `[5,7]`, `[5,0]` et
`[5,0,0]`. Les tests `null`, `[]`, `[0]`, `[5,7]` et `[5,0,0]` suffisent
pour les 11 chemins premiers ; `[5,0]` est un cas supplémentaire qui exerce
la transition « non-zéro → zéro ». `[5,0,0]` couvre les rotations du cycle
`3 → 4 → 5 → 6 → 3`.

### 2.7 Ce que dit JaCoCo

| Classe | Instructions | Branches | Lignes |
|---|---:|---:|---:|
| `ArrayOperations` | 100 % (37/37) | 100 % (6/6) | 100 % (13/13) |

- Le test NC seul couvre **5/6 branches** : il manque la branche
  `x[i] != 0`.
- Le test EC ajoute `[5]` et couvre cette branche : **6/6**.
- Le rapport final agrège tous les tests, donc **100 %**.

### 2.8 Pourquoi chaque test est nécessaire

| Test | Raison |
|---|---|
| `null` | Seul moyen de visiter le nœud 8 et l'arc `1 → 8` |
| `[]` | Couvre la sortie de boucle `3 → 7` sans entrer dans le corps |
| `[0]` | Couvre `count++`, l'arc `4 → 5` et le retour `7` |
| `[5]` | Couvre la branche non-zéro `4 → 6` |
| `[5,7]` | Couvre deux itérations non-zéro et les paires `3→4→6`, `4→6→3`, `6→3→4` |
| `[5,0]` | Couvre la transition non-zéro → zéro (cas supplémentaire) |
| `[5,0,0]` | Couvre les rotations du cycle avec plusieurs zéros |

---

## 3. TP Thermostat

### 3.1 Prédicat et clauses

```text
P = (a OR (b AND c)) AND d

a = curTemp < dTemp - thresholdDiff
b = override
c = curTemp < overTemp - thresholdDiff
d = timeSinceLastRun > minLag
```

Les valeurs de base des tests sont :

```text
curTemp = 60
thresholdDiff = 2
minLag = 10
```

### 3.2 Conditions de détermination GACC

Pour une clause `x`, la condition de détermination est :

```text
p_x = P[x=V] XOR P[x=F]
```

Elle est vraie lorsque changer `x` change la valeur de `P`. Les formules
simplifiées sont :

| Clause | `p_x` |
|---|---|
| `a` | `d AND NOT(b AND c)` |
| `b` | `d AND NOT(a) AND c` |
| `c` | `d AND NOT(a) AND b` |
| `d` | `a OR (b AND c)` |

**GACC** demande, pour chaque clause `x`, deux tests :

- un test avec `x = V` et `p_x = V` ;
- un test avec `x = F` et `p_x = V`.

### 3.3 Les 5 tests GACC

| Test | Ligne | a | b | c | d | dTemp | override | overTemp | tsl | P | runTime | Chemin |
|---|---:|---|---|---|---|---:|---|---:|---:|---|---:|---|
| T1 | 4 | F | F | V | V | 60 | false | 63 | 11 | F | 0 | p3 |
| T2 | 6 | F | V | F | V | 60 | true | 60 | 11 | F | 0 | p3 |
| T3 | 7 | F | V | V | F | 60 | true | 63 | 10 | F | 0 | p3 |
| T4 | 8 | F | V | V | V | 60 | true | 63 | 11 | V | 3 | p1 |
| T5 | 10 | V | F | F | V | 63 | false | 60 | 11 | V | 3 | p2 |

Rappel : le numéro de ligne est `1 + (a×8 + b×4 + c×2 + d×1)` avec `F=0`
et `V=1`.

### 3.4 Paires GACC et justification

| Clause | `p_x` | Paire | `x=V` | `x=F` | Pourquoi `p_x` est vrai |
|---|---|---|---|---|---|
| `a` | `d AND NOT(b AND c)` | (10, 4) | ligne 10 | ligne 4 | `d=V` et `b AND c=F` |
| `b` | `d AND NOT(a) AND c` | (8, 4) | ligne 8 | ligne 4 | `d=V`, `a=F`, `c=V` |
| `c` | `d AND NOT(a) AND b` | (8, 6) | ligne 8 | ligne 6 | `d=V`, `a=F`, `b=V` |
| `d` | `a OR (b AND c)` | (8, 7) | ligne 8 | ligne 7 | ligne 8 : `b AND c=V` ; ligne 7 : `b AND c=V` |

### 3.5 Pourquoi 5 tests ?

1. La clause `b` n'a **qu'une seule paire faisable** : `(8, 4)`. Donc les
   lignes 8 et 4 sont obligatoires.
2. La clause `c` n'a **qu'une seule paire faisable** : `(8, 6)`. Donc la
   ligne 6 est obligatoire.
3. La clause `d` a besoin d'une ligne avec `d=F` et `p_d=V`. La plus petite
   est la ligne 7 (les lignes 9, 11, 13 et 15 fonctionneraient aussi). On
   ajoute 7.
4. La clause `a` a besoin d'une ligne avec `a=V` et `p_a=V`. La plus petite
   est la ligne 10 (12 ou 14 fonctionneraient aussi). On ajoute 10.

Total : **5 tests**. Le jeu n'est pas unique, mais il est **minimal** pour
cette combinaison de couverture GACC et des trois chemins du CFG. Le script
`smt.py` génère et vérifie des témoins satisfaisables pour les paires GACC ;
la sélection des cinq lignes reste documentée dans ce guide.

### 3.6 CFG et chemins

```text
                    dTemp = getSetting()
                             |
                 P = (a || (b && c)) && d
                     /                 \
                  P vrai              P faux
                    |                    |
        timeNeeded = |dTemp-curTemp|    runTime = 0
                    |                    setHeaterOn(false)
               override ?                return false
                /        \
              oui         non
               |           |
    timeNeeded = |overTemp-curTemp|
               \           /
             setRunTime(timeNeeded)
             setHeaterOn(true)
             return true
```

| Chemin | Condition | Test |
|---|---|---|
| p1 = `1 → 2 → 3 → 4 → 5 → S` | `P=V`, `override=V` | ligne 8 |
| p2 = `1 → 2 → 3 → 5 → S` | `P=V`, `override=F` | ligne 10 |
| p3 = `1 → 6 → S` | `P=F` | lignes 4, 6, 7 |

Le jeu JUnit sélectionné couvre les 8 arcs du CFG :

| Arc | Test |
|---|---|
| 1 → 2 | p1, p2 |
| 1 → 6 | p3 |
| 2 → 3 | p1, p2 |
| 3 → 4 | p1 |
| 3 → 5 | p2 |
| 4 → 5 | p1 |
| 5 → S | p1, p2 |
| 6 → S | p3 |

### 3.7 Ce que dit JaCoCo

| Classe | Instructions | Branches | Lignes |
|---|---:|---:|---:|
| `Thermostat` | 100 % (131/131) | 100 % (16/16) | 100 % (38/38) |

Les 16 branches correspondent aux évaluations court-circuit de `a`, `b`, `c`,
`d` et au `if (override)`. Les 5 tests GACC couvrent toutes ces branches. Les
tests de limites vérifient les comparaisons strictes, et le test de régression
vérifie la remise à zéro de `runTime`.

### 3.8 Le bug corrigé : `runTime`

Dans la version d'origine, `runTime` n'était pas remis à zéro lorsque le
chauffage s'éteignait. Un ancien temps de chauffe pouvait donc rester en
mémoire. La méthode fait maintenant :

```java
} else {
    setRunTime(0); // chauffage éteint : pas de temps de chauffe
    setHeaterOn(false);
    return false;
}
```

Le test `runTimeIsResetWhenTheHeaterIsTurnedOff` vérifie ce comportement.

---

## 4. Commandes

Depuis le dossier `tp` :

```powershell
.\mvnw.cmd clean test      # tous les tests
.\coverage.ps1             # tests du TP + résumé JaCoCo
py src/test/java/tn/fst/tp/smt.py   # analyse GACC / CFG du Thermostat
py ..\graph_coverage_smt.py         # témoins de chemins pour numZero
```

Résultat attendu de `.\coverage.ps1` :

```text
Class           Instructions   Branches     Lines
-----           ------------   --------     -----
ArrayOperations 100% (37/37)   100% (6/6)   100% (13/13)
Thermostat      100% (131/131) 100% (16/16) 100% (38/38)
```

---

## 5. Questions probables du professeur

**Q1. Pourquoi `null` est-il présent dans les quatre jeux NumZero ?**
C'est le seul test qui visite le nœud 8 et l'arc `1 → 8`. Sans lui, NC, EC,
EPC et PPC sont incomplets.

**Q2. Pourquoi `[]` est-il nécessaire ?**
Il couvre l'arc `3 → 7` (sortie de boucle) sans exécuter le corps. C'est
notamment nécessaire pour la paire `2 → 3 → 7`.

**Q3. Pourquoi `[5,7]` est-il nécessaire ?**
Il couvre la branche non-zéro et deux itérations, donc les paires
`3 → 4 → 6`, `4 → 6 → 3` et `6 → 3 → 4`.

**Q4. Quelle est la différence entre NC et EC ?**
NC demande de visiter chaque nœud ; EC demande de traverser chaque arc.
`{null, [0]}` donne NC, mais laisse l'arc `4 → 6` non couvert. `[5]` ajoute
cet arc.

**Q5. Pourquoi JaCoCo affiche 100 % alors que le test NC seul donne 5/6
branches ?**
JaCoCo agrège tous les tests de la classe. Le test NC seul couvre 5/6
branches ; le test EC ajoute `[5]` et couvre la sixième.

**Q6. Pourquoi 5 tests pour le Thermostat ?**
Les clauses `b` et `c` forcent les lignes 8, 4 et 6. La clause `d` ajoute la
ligne 7, et la clause `a` ajoute la ligne 10. Ce choix couvre GACC ainsi que
les trois chemins du CFG ; le script `smt.py` fournit les témoins Z3
satisfaisables pour les paires GACC.

**Q7. Qu'est-ce que `p_x` ?**
C'est la condition de détermination :
`p_x = P[x=V] XOR P[x=F]`. Elle est vraie quand `x` influence `P`. GACC
demande un test avec `x=V` et un avec `x=F`, les deux avec `p_x=V`.

**Q8. Pourquoi la ligne 8 sert-elle à `b`, `c` et `d` ?**
Elle a `b=V`, `c=V` et `d=V`. Elle est donc la ligne « vraie » pour `b` et
`c`, et la ligne `d=V` pour `d`.

**Q9. Pourquoi la ligne 10 ?**
C'est la plus petite ligne avec `a=V` et `p_a=V`. Elle couvre aussi le chemin
p2 (`override=false`).

**Q10. Le jeu GACC est-il unique ?**
Non. Les lignes 8, 4 et 6 sont forcées. Pour `d`, on peut choisir 7, 9, 11,
13 ou 15 ; pour `a`, on peut choisir 10, 12 ou 14. Le script choisit la plus
petite combinaison.

**Q11. Tous les chemins sont-ils faisables ?**
Oui. Les cas JUnit couvrent p1, p2 et p3. Le script `smt.py` se concentre sur
les paires GACC des quatre clauses et ne produit pas lui-même une vérification
de faisabilité du CFG.

**Q12. Pourquoi Z3 n'est-il pas une dépendance Maven ?**
Z3 sert à concevoir et vérifier les cas de test. Les tests JUnit sont
déterministes et n'ont pas besoin du solveur à l'exécution.

**Q13. Pourquoi `runTime` vaut-il 0 pour les lignes 4, 6 et 7 ?**
Le chauffage est éteint. La méthode remet `runTime` à 0 dans la branche
`else`, ce qui évite de garder une ancienne valeur.

**Q14. Pourquoi les tests de limites ?**
Les comparaisons sont strictes : `curTemp < dTemp - thresholdDiff` et
`timeSinceLastRun > minLag`. Les tests vérifient que l'égalité ne déclenche
pas le chauffage.

---

## 6. Fichiers

Chemins relatifs à ce dossier (`tp/docs`).

| Fichier | Rôle |
|---|---|
| `../src/main/java/tn/fst/tp/ArrayOperations.java` | Code de `numZero` |
| `../src/test/java/tn/fst/tp/NumZeroTest.java` | Tests NC, EC, EPC, PPC |
| `../src/main/java/tn/fst/tp/Thermostat.java` | Code de `turnHeaterOn` |
| `../src/test/java/tn/fst/tp/ThermostatSmtTest.java` | Tests GACC, limites et régression |
| `../src/test/java/tn/fst/tp/smt.py` | Génération/vérification GACC avec Z3 |
| `../../graph_coverage_smt.py` | Génération des témoins de chemins NumZero |
| `../coverage.ps1` | Exécution des tests + résumé JaCoCo |
