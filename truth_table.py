def to_tuple(formula):
    if isinstance(formula, list):
        return tuple(to_tuple(x) for x in formula)
    return formula



def get_atoms(formula):
    if isinstance(formula, str):
        return {formula}
    op = formula[0]
    if op in ('~', '&', '|', '->', '<->'):
        atoms = set()
        for part in formula[1:]:
            atoms |= get_atoms(part)
        return atoms
    return {to_tuple(formula)}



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
    return values[to_tuple(formula)]



def make_truth_table(atoms):
    n = len(atoms)
    table = []
    for row_num in range(2 ** n):
        bin_str = format(row_num, f'0{n}b')
        row_dict = {}
        for i in range(n):
            row_dict[atoms[i]] = (bin_str[i] == '1')
        table.append(row_dict)
    return table
