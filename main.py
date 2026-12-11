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
            f.write(f"{len(set(self.vars))} {len(self.cnf)}\n")
            for clause in self.cnf:
                for literal in clause:
                    lit = literal[1:] if literal.startswith("-") else literal
                    index = self.vars.index(lit) + 1
                    f.write(f"{'-' if literal.startswith('-') else ''}{index} ")
                f.write(" 0\n")
        try:
            result = subprocess.run([glucose, "-model", "test.cnf"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            return result.stdout
        except Exception as e:
            print(f"An error occurred while running the SAT solver: {e}")
            return None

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
        # Each row can only have one colored queen
        # w11 => -b11 and -b12 and -b13 and ... and -b1k
        # (-w11 or -b11) and (-w11 or -b12) and ... and (-w11 or -b1k)
        for i in range(1, self.n + 1):
            for j in range(1, self.n + 1):
                for l in range(j + 1, self.n + 1):
                    self.cnf.append([f"-w{i};{j}", f"-b{i};{l}"])
                    self.cnf.append([f"-b{i};{j}", f"-w{i};{l}"])

    def column_exclusivity(self):
        # Each column can only have one colored queen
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
        At least k queens must be placed on the board

        We will use a helper variable to represent the number of queens placed on the board.
        cwxy will be true if there are at least x white queens placed on the board in the first y rows. 
        Similarly, cbxy will be true if there are at least x black queens placed on the board in the first y rows.

        cwxy => cwx(y-1) or (wy and cw(x-1)(y-1))

        (-cwxy or cwx(y-1) or wy) and (-cwxy or cwx(y-1) or cw(x-1)(y-1))


        cwx(y-1) or (wxy and cw(x-1)(y-1)) => cwxy
        
        (-cwx(y-1) or cwxy) and ((-wy or -cw(x-1)(y-1)) or cwxy)
        '''
        for x in range(1, self.k + 1):
            for y in range(1, self.n * self.n + 1):
                for c in ["w", "b"]:
                    # cwxy => cwx(y-1) or (wxy and cw(x-1)(y-1))
                    self.cnf.append([f"-c{c};{x};{y}", f"c{c};{x};{y-1}", f"{c}{(y-1)//self.n+1};{(y-1)%self.n+1}"])
                    self.cnf.append([f"-c{c};{x};{y}", f"c{c};{x};{y-1}", f"c{c};{x-1};{y-1}"])
                    self.vars.append(f"c{c};{x};{y}")

                    # cwx(y-1) or (wxy and cw(x-1)(y-1)) => cwxy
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

        self.cnf.append
        
        

    def print_result(self, result):
        if result is None:
            print("No result to display.")
            return

        model = []

        for line in result.splitlines():
            if line.startswith("s"):
                print(line)

            elif line.startswith("v"):
                model.extend(line.split()[1:])

        if model:
            self.pretty_print(model)

    def pretty_print(self, model):
        white = model[:self.n * self.n]
        black = model[self.n * self.n:]

        for i in range(self.n):
            row = ""
            for j in range(self.n):
                if not white[i * self.n + j].startswith("-"):
                    row += "W "
                elif not black[i * self.n + j].startswith("-"):
                    row += "B "
                else:
                    row += ". "
            print(row.strip())



def main():
    solver = SATSolver(n=12, k=15)
    solver.print_result(solver.solve())
if __name__ == "__main__":
    main()
