import argparse
import subprocess
import sys

DEFAULT_GLUCOSE = "/home/endli/glucose/simp/glucose"

class SATSolver:

    def __init__(self, n=8, k=2):
        self.cnf = []
        self.vars = []
        self.ids = {}
        self.n = n
        self.k = k
        self.create_vars()
        self.cell_exclusivity()
        self.row_exclusivity()
        self.column_exclusivity()
        self.diagonal_exclusivity()
        self.at_least_k_queens()

    def solve(self, glucose=DEFAULT_GLUCOSE, cnf_path="test.cnf"):
        # Map variable names to DIMACS indices 1..N (order of first appearance,
        # so w-variables are 1..n^2 and b-variables n^2+1..2n^2)
        self.ids = {name: i + 1 for i, name in enumerate(dict.fromkeys(self.vars))}

        with open(cnf_path, "w") as f:
            f.write(f"p cnf {len(self.ids)} {len(self.cnf)}\n")
            for clause in self.cnf:
                lits = []
                for literal in clause:
                    if literal.startswith("-"):
                        lits.append(str(-self.ids[literal[1:]]))
                    else:
                        lits.append(str(self.ids[literal]))
                f.write(" ".join(lits) + " 0\n")

        try:
            result = subprocess.run([glucose, "-model", cnf_path], capture_output=True, text=True, encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"An error occurred while running the SAT solver: {e}", file=sys.stderr)
            return None

        # Glucose exits with 10 (SAT) or 20 (UNSAT); anything else is an error
        if result.returncode not in (10, 20):
            print(f"SAT solver failed (exit code {result.returncode}):\n{result.stderr}", file=sys.stderr)
            return None
        return result.stdout

    def create_vars(self):
        for i in range(1, self.n + 1):
            for j in range(1, self.n + 1):
                self.vars.append(f"w{i};{j}")
        for i in range(1, self.n + 1):
            for j in range(1, self.n + 1):
                self.vars.append(f"b{i};{j}")

    def cell_exclusivity(self):
        # A cell cannot be both white and black
        for i in range(1, self.n + 1):
            for j in range(1, self.n + 1):
                self.cnf.append([f"-w{i};{j}", f"-b{i};{j}"])

    def row_exclusivity(self):
        # A row cannot contain both a white and a black queen
        # (queens of the same colour may share a row)
        # w11 => -b12 and -b13 and ... and -b1n
        # (-w11 or -b12) and (-w11 or -b13) and ... and (-w11 or -b1n)
        for i in range(1, self.n + 1):
            for j in range(1, self.n + 1):
                for l in range(j + 1, self.n + 1):
                    self.cnf.append([f"-w{i};{j}", f"-b{i};{l}"])
                    self.cnf.append([f"-b{i};{j}", f"-w{i};{l}"])

    def column_exclusivity(self):
        # A column cannot contain both a white and a black queen
        for j in range(1, self.n + 1):
            for i in range(1, self.n + 1):
                for l in range(i + 1, self.n + 1):
                    self.cnf.append([f"-w{i};{j}", f"-b{l};{j}"])
                    self.cnf.append([f"-b{i};{j}", f"-w{l};{j}"])

    def diagonal_exclusivity(self):
        # No two black and white queens can attack another diagonally
        for i in range(1, self.n + 1):
            for j in range(1, self.n + 1):
                for d in range(1, self.n + 1):
                    # Down-right diagonal
                    if i + d <= self.n and j + d <= self.n:
                        self.cnf.append([f"-w{i};{j}", f"-b{i+d};{j+d}"])
                        self.cnf.append([f"-b{i};{j}", f"-w{i+d};{j+d}"])

                    # Down-left diagonal
                    if i + d <= self.n and j - d >= 1:
                        self.cnf.append([f"-w{i};{j}", f"-b{i+d};{j-d}"])
                        self.cnf.append([f"-b{i};{j}", f"-w{i+d};{j-d}"])

    def at_least_k_queens(self):
        '''
        At least k queens of each colour must be placed on the board

        We will use a helper variable to represent the number of queens placed on the board.
        Cells are numbered 1..n^2 row by row; cell y is (row (y-1)//n + 1, column (y-1)%n + 1).
        cwxy will be true if there are at least x white queens placed in the first y cells.
        Similarly, cbxy will be true if there are at least x black queens placed in the first y cells.

        cwxy => cwx(y-1) or (wy and cw(x-1)(y-1))

        (-cwxy or cwx(y-1) or wy) and (-cwxy or cwx(y-1) or cw(x-1)(y-1))


        cwx(y-1) or (wy and cw(x-1)(y-1)) => cwxy

        (-cwx(y-1) or cwxy) and ((-wy or -cw(x-1)(y-1)) or cwxy)
        '''
        for x in range(1, self.k + 1):
            for y in range(1, self.n * self.n + 1):
                for c in ["w", "b"]:
                    # cwxy => cwx(y-1) or (wy and cw(x-1)(y-1))
                    self.cnf.append([f"-c{c};{x};{y}", f"c{c};{x};{y-1}", f"{c}{(y-1)//self.n+1};{(y-1)%self.n+1}"])
                    self.cnf.append([f"-c{c};{x};{y}", f"c{c};{x};{y-1}", f"c{c};{x-1};{y-1}"])
                    self.vars.append(f"c{c};{x};{y}")

                    # cwx(y-1) or (wy and cw(x-1)(y-1)) => cwxy
                    self.cnf.append([f"-c{c};{x};{y-1}", f"c{c};{x};{y}"])
                    self.cnf.append([f"-{c}{(y-1)//self.n+1};{(y-1)%self.n+1}", f"-c{c};{x-1};{y-1}", f"c{c};{x};{y}"])


        self.cnf.extend([[f"c{c};{self.k};{self.n * self.n}"] for c in ["w", "b"]])

        for c in ["w", "b"]:
            for x in range(1, self.k + 1):
                self.cnf.append([f"-c{c};{x};0"])
                self.vars.append(f"c{c};{x};0")

            for y in range(0, self.n * self.n + 1):
                self.cnf.append([f"c{c};0;{y}"])
                self.vars.append(f"c{c};0;{y}")



    def print_result(self, result, stats=False):
        if result is None:
            print("No result to display.")
            return

        model = []

        for line in result.splitlines():
            if line.startswith("s"):
                print(line)

            elif line.startswith("c") and stats:
                print(line)

            elif line.startswith("v"):
                model.extend(int(lit) for lit in line.split()[1:])

        if model:
            self.pretty_print(model)

    def pretty_print(self, model):
        true_vars = {lit for lit in model if lit > 0}

        for i in range(1, self.n + 1):
            row = ""
            for j in range(1, self.n + 1):
                if self.ids[f"w{i};{j}"] in true_vars:
                    row += "W "
                elif self.ids[f"b{i};{j}"] in true_vars:
                    row += "B "
                else:
                    row += ". "
            print(row.strip())


def is_sat(result):
    return any(line.strip() == "s SATISFIABLE" for line in result.splitlines())


def print_cnf(path):
    with open(path) as f:
        print(f.read(), end="")


def main():
    parser = argparse.ArgumentParser(description="Armies of queens: decide (or maximise) the size k of two non-attacking queen armies on an n x n board using Glucose.")
    parser.add_argument("n", type=int, help="size of the board")
    parser.add_argument("k", type=int, nargs="?", help="size of each army; if omitted, the maximum k is searched for")
    parser.add_argument("--solver", default=DEFAULT_GLUCOSE, help="path to the Glucose binary")
    parser.add_argument("--cnf", default="test.cnf", help="where to write the generated DIMACS CNF")
    parser.add_argument("--print-cnf", action="store_true", help="print the generated DIMACS CNF")
    parser.add_argument("--stats", action="store_true", help="print the SAT solver statistics")
    args = parser.parse_args()

    n = args.n

    # Decision variant: is there a solution with two armies of size at least k?
    if args.k is not None:
        sat_solver = SATSolver(n, args.k)
        result = sat_solver.solve(args.solver, args.cnf)
        if args.print_cnf:
            print_cnf(args.cnf)
        if result is None:
            sys.exit(1)
        sat_solver.print_result(result, args.stats)
        return

    # Max variant: increase k until the formula becomes unsatisfiable
    k = 0
    last_sat = None
    last_sat_solver = None

    while True:
        sat_solver = SATSolver(n, k)
        print(f"Trying to place {k} queens of each colour on a {n}x{n} board...")
        result = sat_solver.solve(args.solver, args.cnf)
        if args.print_cnf:
            print_cnf(args.cnf)
        if result is None:
            sys.exit(1)
        sat_solver.print_result(result, args.stats)
        if not is_sat(result):
            break
        last_sat = result
        last_sat_solver = sat_solver
        k += 1

    print(f"Maximum size of the armies on a {n}x{n} board: {k - 1}")
    last_sat_solver.print_result(last_sat)

if __name__ == "__main__":
    main()