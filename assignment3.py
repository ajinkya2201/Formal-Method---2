 
#======================== remove comments ========================================


def remove_comments(code):
    lines = code.split("\n")
    result = []

    for line in lines:
        # remove single line comment
        if "//" in line:
            line = line.split("//")[0]
        result.append(line)

    return "\n".join(result)

#==================== statement extract ===============================

def extract_statements(code):

    code = code.replace("{" , "").replace("}","")
    code = code.replace(")", ");")
    code = code.replace("\n"," ")
    raw_statements = code.split(";")

    statements = []


    for stmt in raw_statements:
        stmt = stmt.strip()

        if stmt == "":
            continue

        if stmt.startswith("#include") or "int main" in stmt or stmt.startswith("return"):
            continue

        if "=" in stmt or stmt.startswith("while"):
            statements.append(stmt)

    return statements

#===================== extract expression ===================================
def extract_expressions(statements):
    expressions = set()

    operators = ['+', '-', '*', '/']

    for stmt in statements:

        # Handle assignment
        if "=" in stmt:
            right = stmt.split("=")[1].strip()

            for op in operators:
                if op in right:
                    parts = right.split(op)
                    if len(parts) == 2:
                        left = parts[0].strip()
                        right_var = parts[1].strip()

                        # Only take variable-variable expressions
                        if left.isalpha() and right_var.isalpha():
                            expressions.add(f"{left}{op}{right_var}")

        # Handle while condition
        elif stmt.startswith("while"):
            condition = stmt[stmt.find("(")+1 : stmt.find(")")]

            for op in operators:
                if op in condition:
                    parts = condition.split(op)
                    if len(parts) == 2:
                        left = parts[0].strip()
                        right_var = parts[1].strip()

                        if left.isalpha() and right_var.isalpha():
                            expressions.add(f"{left}{op}{right_var}")

    return expressions

#=========================Build control flow graph ===============================

def build_cfg(statements):
    cfg = {}
    n = len(statements)

    for i in range(n):
        current = f"S{i+1}"

        # Last statement (default exit)
        if i == n - 1:
            cfg[current] = ["EXIT"]
            continue

        next_stmt = f"S{i+2}"

        stmt = statements[i]

        # Handle while
        if stmt.startswith("while"):
            # next is loop body
            body = next_stmt

            # find last statement of loop body
            # (in your case it's next 2 statements → S4, S5)
            loop_end = f"S{n}"   # last statement

            cfg[current] = [body, "EXIT"]

        else:
            cfg[current] = [next_stmt]

    # Fix loop back (VERY IMPORTANT)
    for i, stmt in enumerate(statements):
        if stmt.startswith("while"):
            loop_start = f"S{i+1}"
            last_stmt = f"S{n}"
            cfg[last_stmt] = [loop_start]

    return cfg

#=============== Gen() and Kill() sets==========================

def compute_gen_kill(statements, expressions):
    GEN = {}
    KILL = {}

    for i, stmt in enumerate(statements):
        s = f"S{i+1}"

        GEN[s] = set()
        KILL[s] = set()

        #  Assignment case
        if "=" in stmt:
            left, right = stmt.split("=")
            left = left.strip()
            right = right.strip()

            # GEN: check if RHS is expression in E
            for expr in expressions:
                if expr.replace("+", " + ").replace("*", " * ") in right:
                    GEN[s].add(expr)

            # KILL: kill expressions containing left variable
            for expr in expressions:
                if left in expr:
                    KILL[s].add(expr)

        # while condition → no GEN/KILL
        elif stmt.startswith("while"):
            pass

    return GEN, KILL

#=================Entry and Exit =========================================

def build_predecessors(cfg):
    pred = {}

    for node in cfg:
        pred[node] = []

    for node in cfg:
        for neighbor in cfg[node]:
            if neighbor != "EXIT":
                pred[neighbor].append(node)

    return pred



def initialize_in_out(statements, expressions):
    IN = {}
    OUT = {}

    for i in range(len(statements)):
        s = f"S{i+1}"

        if s == "S1":
            IN[s] = set()   # entry
        else:
            IN[s] = set(expressions)

        OUT[s] = set()

    return IN, OUT

def compute_in_out(statements, cfg, GEN, KILL, expressions):
    pred = build_predecessors(cfg)
    IN, OUT = initialize_in_out(statements, expressions)

    changed = True

    while changed:
        changed = False

        for i in range(len(statements)):
            s = f"S{i+1}"

            #  Compute IN
            if pred[s]:
                new_in = set(expressions)
                for p in pred[s]:
                    new_in = new_in.intersection(OUT[p])
            else:
                new_in = IN[s]

            #  Compute OUT
            new_out = GEN[s].union(new_in - KILL[s])

            #  Check change
            if new_in != IN[s] or new_out != OUT[s]:
                changed = True

            IN[s] = new_in
            OUT[s] = new_out

    return IN, OUT



# Main


with open("input.c",'r') as f:
    code = f.read()


#=======1===========   
clean_code = remove_comments(code)
statements = extract_statements(clean_code)

# print(code)

# print(clean_code)

#========2=========
print(statements)

for i, stmt in enumerate(statements):
    print(f"S{i+1}: {stmt}")

#=========3=========
E = extract_expressions(statements)

print("Expressions :", E)

# ======4==========
cfg = build_cfg(statements)

for k, v in cfg.items():
    print(k, "→", v)

#=========5=========

GEN, KILL = compute_gen_kill(statements, E)
print("\nGEN() and KILL() \n")
for s in GEN:
    print(f"{s} → GEN: {GEN[s]}, KILL: {KILL[s]}")

#=========6==========

IN, OUT = compute_in_out(statements, cfg, GEN, KILL, E)

print("\nENTRY AND EXIT\n")
for s in IN:
    print(f"{s} → IN: {IN[s]}, OUT: {OUT[s]}")



