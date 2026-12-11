import subprocess
from itertools import combinations

glucose = "/home/endli/glucose/simp/glucose"

class SATSolver:
    cnf = []
    vars = []
    k = 0
    n = 0

    def __init__(self, n=8, k=2):
        self.n = n
        self.k = k
        self.create_vars()
        self.cell_exclusivity()
        self.row_exclusivity()
        self.column_exclusivity()
        self.diagonal_exclusivity()
        self.at_least_k_queens()

    def solve(self):
        with open("test.cnf", "w") as f:
            f.write("p cnf ")
            for i in range(len(self.vars)):
                f.write(f"{i+1} ")
            f.write("\n")
            for clause in self.cnf:
                for literal in clause:
                    lit = literal[1:] if literal.startswith("-") else literal
                    index = self.vars.index(lit) + 1
                    f.write(f"{'-' if literal.startswith('-') else ''}{index} ")
                f.write(" 0\n")
        try:
            result = subprocess.run([glucose, "test.cnf"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            return result.stdout
        except Exception as e:
            print(f"An error occurred while running the SAT solver: {e}")
            return None

    def create_vars(self):
        for i in range(1, self.n + 1):
            for j in range(1, self.n + 1):
                for c in ["w", "b"]:
                    self.vars.append(f"{c}{i}{j}")

    def cell_exclusivity(self):
        # A cell cannot be both white and black
        for i in range(1, self.n + 1):
            for j in range(1, self.n + 1):
                self.cnf.append([f"-w{i}{j}", f"-b{i}{j}"])

    def row_exclusivity(self):
        # Each row can only have one colored queen
        # w11 => -b11 and -b12 and -b13 and ... and -b1k
        # (-w11 or -b11) and (-w11 or -b12) and ... and (-w11 or -b1k)
        for i in range(1, self.n + 1):
            for j in range(1, self.n + 1):
                for l in range(j + 1, self.n + 1):
                    self.cnf.append([f"-w{i}{j}", f"-b{i}{l}"])
                    self.cnf.append([f"-b{i}{j}", f"-w{i}{l}"])

    def column_exclusivity(self):
        # Each column can only have one colored queen
        for j in range(1, self.n + 1):
            for i in range(1, self.n + 1):
                for l in range(i + 1, self.n + 1):
                    self.cnf.append([f"-w{i}{j}", f"-b{l}{j}"])
                    self.cnf.append([f"-b{i}{j}", f"-w{l}{j}"])

    def diagonal_exclusivity(self):
        # No two black and white queens can attack another diagonally
        for i in range(1, self.n + 1):
            for j in range(1, self.n + 1):
                for d in range(1, self.n + 1):
                    # Down-right diagonal
                    if i + d <= self.n and j + d <= self.n:
                        self.cnf.append([f"-w{i}{j}", f"-b{i+d}{j+d}"])
                        self.cnf.append([f"-b{i}{j}", f"-w{i+d}{j+d}"])

                    # Down-left diagonal
                    if i + d <= self.n and j - d >= 1:
                        self.cnf.append([f"-w{i}{j}", f"-b{i+d}{j-d}"])
                        self.cnf.append([f"-b{i}{j}", f"-w{i+d}{j-d}"])

    def at_least_k_queens(self):
        # At least k queens must be placed on the board
        # This can be represented as a combination of clauses ensuring that at least k variables are true
        white = [f"w{i}{j}" for i in range(1, self.n + 1) for j in range(1, self.n + 1)]
        black = [f"b{i}{j}" for i in range(1, self.n + 1) for j in range(1, self.n + 1)]

        subset_size = len(white) - self.k + 1

        for combination in combinations(white, subset_size):
            self.cnf.append(list(combination))

        for combination in combinations(black, subset_size):
            self.cnf.append(list(combination))
            



def main():
    solver = SATSolver(n=8, k=5)
    for line in solver.solve().splitlines():
        print(line)

if __name__ == "__main__":
    main()
