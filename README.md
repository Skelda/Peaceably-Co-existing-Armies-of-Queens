# Armády dam – SAT solver

## Popis projektu

Projekt řeší problém *Armáda dam* pomocí SAT solveru Glucose.

Na šachovnici o rozměrech $n*n$ je potřeba umístit dvě armády dam - bílou a černou - tak, aby se žádné dvě dámy opačných barev vzájemně neohrožovaly.

Program podporuje dvě varianty problému:

- **Rozhodovací varianta:** Zjistí, zda lze na šachovnici umístit alespoň $k$ dam každé barvy.
- **Maximalizační varianta:** Najde maximální možný počet dam každé barvy, který lze na šachovnici umístit.

## Spuštění

```
python3 main.py <n> [k] [options]
```

### Povinné argumenty

| Argument | Popis |
|---|---|
| `n` | Rozměr šachovnice |

### Volitelné argumenty

| Argument | Popis |
|---|---|
| `k` | Požadovaná velikost armád (pokud se k vynechá, pak se spustí maximalizační varianta|
| `--solver PATH` | Cesta ke spustitelnému souboru Glucose |
| `--cnf PATH` | Cesta k výstupnímu CNF souboru ve formátu DIMACS. Výchozí hodnota: `test.cnf` |
| `--print-cnf` | Vypíše vygenerovanou CNF formuli na standardní výstup |
| `--stats` | Vypíše statistiky poskytnuté SAT solverem |

## SAT encoding

Pro reprezentaci obsazení jednotlivých políček jsou zavedeny dvě skupiny proměnných:

- $w_{i,j}$: Na políčku $(i,j)$ se nachází bílá dáma.
- $b_{i,j}$: Na políčku $(i,j)$ se nachází černá dáma.

### Omezení vzájemného ohrožování

Do výsledné CNF formule jsou přidána následující omezení:

- Bílé a černé dámy nemohou sdílet pole.

    $\neg w_{i,j} \lor \neg b_{i,j}$

- Bílé a černé dámy nemohou být umístěny ve stejném řádku

    $\neg w_{i,j} \lor \neg b_{i,l}$ pro každé $i$, $j < l$, a symetricky:

    $\neg b_{i,j} \lor \neg w_{i,l}$ pro každé $i$, $j < l$.

- Bílé a černé dámy nemohou být umístěny ve stejném sloupci

    $\neg w_{i,j} \lor \neg b_{l,j}$ pro každé $j$, $i < l$, a symetricky:

    $\neg b_{i,j} \lor \neg w_{l,j}$ pro každé $j$, $i < l$.

- Bílé a černé dámy nemohou být umístěny na stejné diagonále

    $\neg w_{i,j} \lor \neg b_{i+d,j+d}$

    $\neg b_{i,j} \lor \neg w_{i+d,j+d}$

    pro každé $i,j,d$, kde $i+d \leq n$ a $j+d \leq n$.

    Analogicky pro opačnou diagonálu:

    $\neg w_{i,j} \lor \neg b_{i+d,j-d}$

    $\neg b_{i,j} \lor \neg w_{i+d,j-d}$

    pro každé $i,j,d$, kde $i+d \leq n$ a $j-d \geq 1$.

### Omezení počtu dam

Pro zajištění minimálního počtu dam využívám čítač, který určuje kolik dam se nachází na předchozích polích.

Označme $C_{c,x,y}$ proměnnou, která je pravdivá právě tehdy, když se mezi prvními $y$ políčky šachovnice nachází alespoň $x$ dam barvy $c$.

$$C_{c,x,y} \iff C_{c,x,y-1} \lor (q_{c,y} \land C_{c,x-1,y-1})$$

kde $q_{c,y}$ označuje přítomnost dámy barvy $c$ na $y$-tém políčku šachovnice. Z $q_{c,y}$ lze odvodit $w_{i,j}$ a proto se doopravdy nejedná o novou proměnnou.

$C_{c,x,y}$ může být pravdivé dvěma způsoby.

- Buď $ C_{c,x,y-1}$, tedy počet $x$ dam byl splněn již pro předchozí pole,
- Nebo $(q_{c,y} \land C_{c,x-1,y-1})$, tedy na předchozích políhch je alespoň $x-1$ dam a na aktuálním poli je také dáma.

#### Přepis ekvivalence

- $c_{w,x,y} \implies c_{w,x,y-1} \lor (w_y \land c_{w,x-1,y-1})$

$$(\neg c_{w,x,y} \lor c_{w,x,y-1} \lor w_y) \land (\neg c_{w,x,y} \lor c_{w,x,y-1} \lor c_{w,x-1y-1})$$

- $c_{w,x,y-1} \lor (w_y \land c_{w,x-1,y-1}) \implies c_{w,x,y}$

$$(\neg c_{w,x,y-1} \lor c_{w,x,y}) \land ((\neg w_y \lor \neg c_{w,x-1,y-1}) \lor c_{w,x,y})$$

Počáteční podmínky jsou nastaveny následovně:

$$C_{c,0,y} = \text{true}$$

$$C_{c,x,0} = \text{false}, \quad x > 0$$

Nakonec jsou do formule přidány podmínky:

$$C_{w,k,n^2}$$

$$C_{b,k,n^2}$$

Tím je zajištěno, že obě armády obsahují alespoň $k$ dam.

## Výstup programu

SAT solver vrací informaci o splnitelnosti formule a v případě SAT také nalezené ohodnocení proměnných.

Nalezené řešení je zobrazeno jako šachovnice o rozměrech $n*n$ s následujícími symboly:

| Symbol | Význam |
|---|---|
| `W` | Bílá dáma |
| `B` | Černá dáma |
| `.` | Prázdné políčko |

## Ukázkové instance

Každá instance je určena rozměrem šachovnice $n$ a požadovaným počtem dam $k$.

Následující instance slouží k ověření obou možných výsledků SAT solveru:

| Instance | Příkaz | Výsledek |
|---|---|---|
| 3×3, 1 dáma každé barvy | `python3 main.py 3 1` | SAT |
| 3×3, 2 dámy každé barvy | `python3 main.py 3 2` | UNSAT |
| 4×4, 2 dámy každé barvy | `python3 main.py 4 2` | SAT |
| 4×4, 3 dámy každé barvy | `python3 main.py 4 3` | UNSAT |
| 5×5, 4 dámy každé barvy | `python3 main.py 5 4` | SAT |
| 5×5, 5 dam každé barvy | `python3 main.py 5 5` | UNSAT |
| 7×7, 7 dam každé barvy | `python3 main.py 7 7` | SAT |
| 7×7, 8 dam každé barvy | `python3 main.py 7 8` | UNSAT |



Netriviální splnitelná instance:

```
> python3 main.py 30 100

s SATISFIABLE
W W . . W W W W W W . . . . . . . . W W . . W . . . W W W .
. W . . . W W W W W . . . . . . . . . W . . . . . . W W . .
. . . . W . W W W W . . . . . . . . W W . . W . . . W . . .
. . . . W W . W W W . . . . . . . . W W . . W . . . . . W .
. . . . W W W . W W . . . . . . . . W . . . W . . . . W W .
. . . . . W W W . W . . . . . . . . . W . . W W . . W W W .
W . . . . . W W W . . . . . . . . . W W . . . . . . W . . .
W W . . . . . W W W . . . . . . . . W W . . . . . . W . . .
. W . . . . . . W W . . . . . . . . W W . . . . . . . . . .
W . . . . . . . . W . . . . . . . . W W . . W W . . . . . .
. W . . . . . . . . . . . . . . . . W . . . W W . . . . . .
. . . . W W . . . . . . . . . . . . . . . . W . . . . . . .
. . . . . W W . . . . . . . . . . . . W . . . . . . . . . .
. . . . . . . . . . B . . . . . B . . . . . . . . . . . . .
. . . . . . . W W . . . . . . . . . W W . . . . . . . . . .
. . . . . . . . . . . . . . B . . . . . . . . . . . . . . .
. . . . . . . . . . . . . B B . . . . . . . . . . . . . . .
. . . . . . . . . . . . B B . . . . . . B . . . . . . . . .
. . . . . . . . . . . . . . . . B B . . . B . . . . . . . .
. . . . . . . . . . . B . . . B B B . . . . . . . . . . . .
. . . . . . . . . . B . . . . B B B . . . . . . . . . . . .
. . . . . . . . . . . . . B . . B B . . B . . . B . . . . .
. . . . . . . . . . . . B . B . . B . . B B . . . B . . . .
. . . . . . . . . . . B B B . B . . . . B B . . . . . . . .
. . . . . . . . . . B B B B B . B . . . B B . . . . . . . .
. . . . . . . . . . B B B B B B . B . . B B . . B . . . . .
. . . B . . . . . . B B B B B B B . . . . B . . B B . . . B
. . B B . . . . . . B B B B B B B B . . . . . . B B . . . .
. . . . . . . . . . B B B B B B B B . . B . . . B B . . . .
. . . . . . . . . . B B B B B B B B . . . B . . B B . . . .
```



Příkazem bez druhého argumentu lze získat maximální velikost armád:

```
python3 main.py 3
python3 main.py 4
python3 main.py 5
python3 main.py 6
python3 main.py 7
```

## Experimenty

Experimenty se zaměřují na závislost výpočetní náročnosti na rozměrech šachovnice.

Pro každou velikost šachovnice je spuštěna maximalizační varianta programu. Měří se celková doba běhu včetně generování CNF formulí a opakovaného spouštění SAT solveru.

Měření lze provést například pomocí nástroje `hyperfine`. 


### Výsledky

Měření bylo provedeno na:

- Procesor: Ryzen 7 3700X
- Operační systém: Ubuntu 22 ve WSL
- RAM: 16GiB
- Python: 3.12.3
- SAT solver: Glucose 4.2.1

Výsledky pro satisfiable experimenty:
|n |	k|	Průměrný čas [s]	|
|---|---|---|
5 × 5	|1|	0,0323|
10 × 10	|1|	0,0398|
15 × 15	|1|	0,0596|
20 × 20	|1|	0,0988|
25 × 25	|1|	0,1645|
30 × 30	|1|	0,2755|
35 × 35	|1|	0,4567|
40 × 40	|1|	0,7190|
45 × 45	|1|	1,0670|
50 × 50	|1|	1,5310|

![SAT](sat.jpg)

Výsledky pro UNSAT vs maxilmalizační problém:
n|k|UNSAT [s]	|	Maximalizace [s]|
|---|---|---|---|
3 × 3|	2|	0,0363		|	0,0375	|
4 × 4|	3|	0,0353		|	0,0418	|
5 × 5|	5|	0,0415		|	0,0581	|
6 × 6|	6|	0,1577		|	0,1784	|
7 × 7|	8|	1,2010		|	1,1430	|
8 × 8|	10	|18,6330	|	18,8980	|

![UNSAT vs Max](unsat_max.jpg)

### Shrnutí

- **SAT s k = 1** roste polynomiálně: zdvojnásobení n zvětší čas zhruba 9krát. Odpovídá to počtu klauzulí O(n³).
- **UNSAT a maximalizace** rostou přibližně exponenciálně. Maximalizace trvá skoro stejně jako samotná UNSAT instance, protože čas určuje poslední, nesplnitelné volání solveru.

### Note
Generativní AI (GPT 6) bylo využito při vytváření tohoto README.md souboru. Konkrétně při úpravách formátování - převážně tabulky - a přepisu logických formulí do markdownu. Veškerý kód v main.py i příklady a experimenty byly vytvořené a napsané mnou.
