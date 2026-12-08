

def parse_formula(text):
    tokens = text.replace('(', ' ( ').replace(')', ' ) ').split()
    def build_tree(toks):
        token = toks.pop(0)
        if token == '(':
            lst = []
            while toks[0] != ')':
                lst.append(build_tree(toks))
            toks.pop(0)
            return lst
        return token
    return build_tree(tokens)


def get_atoms(formula):
    if isinstance(formula, str):
        return {formula}
    atoms = set()
    for part in formula[1:]:
        atoms |= get_atoms(part)
    return atoms


def evaluate(formula, values):
    if isinstance(formula, str):
        return values[formula]
    op = formula[0]
    if op == '~':
        return not evaluate(formula[1], values)
    elif op == '&':
        return evaluate(formula[1], values) and evaluate(formula[2], values)
    elif op == '|':
        return evaluate(formula[1], values) or evaluate(formula[2], values)
    elif op == '->':
        return (not evaluate(formula[1], values)) or evaluate(formula[2], values)
    elif op == '<->':
        return evaluate(formula[1], values) == evaluate(formula[2], values)


def make_truth_table(atoms):
    n = len(atoms)
    table = []
    for row_num in range(2 ** n):
        bin_str = format(row_num, f'0{n}b')
        row_dict = {}
        for i in range(n):
            # '1' стає True, '0' стає False
            row_dict[atoms[i]] = (bin_str[i] == '1')
        table.append(row_dict)
    return table


def check_proof(axioms, goal, steps):
    proven = {}
    for num, formula, rule, args in steps:
        ok = False
        if rule == 'axiom':
            axiom_name = args[0]
            if axiom_name in axioms and axioms[axiom_name] == formula:
                ok = True
        elif rule == 'mp':
            f1 = proven[int(args[0])]
            f2 = proven[int(args[1])]
            if f2 == ['->', f1, formula] or f1 == ['->', f2, formula]:
                ok = True
        elif rule == 'taut':
            cited = []
            for i in args:
                cited.append(proven[int(i)])
            atoms_set = get_atoms(formula)
            for f in cited:
                atoms_set |= get_atoms(f)
            atoms = list(atoms_set)

            ok = True
            for vals in make_truth_table(atoms):
                premises_are_true = True
                for f in cited:
                    if not evaluate(f, vals):
                        premises_are_true = False
                        break

                if premises_are_true and not evaluate(formula, vals):
                    ok = False
                    break

        if not ok:
            print(f"Помилка у {num}, правило '{rule}' застосовано неправильно")
            return False

        proven[num] = formula
        print(f"Крок {num} правильний")
    if steps and proven[steps[-1][0]] == goal:
        print("\nДоведення правильне")
        return True
    else:
        print("\nДоведення неправильне")
        return False


axioms = {}
goal = None
steps = []

print("Вводьте рядки доведення. Коли закінчите — натисніть Enter на порожньому рядку:\n")
while True:
    line = input().strip()
    if line == "":
        break

    if line.startswith('AXIOM '):
        parts = line.split(' ', 2)
        axioms[parts[1]] = parse_formula(parts[2])

    elif line.startswith('GOAL '):
        goal = parse_formula(line[5:].strip())

    elif line.startswith('STEP '):
        left, right = line.split(' RULE ')
        left_parts = left.split(' ', 2)
        step_num = int(left_parts[1])
        formula = parse_formula(left_parts[2])
        rule_parts = right.split()
        steps.append((step_num, formula, rule_parts[0], rule_parts[1:]))
print("-" * 40)
check_proof(axioms, goal, steps)
