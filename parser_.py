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


def load_proof_file(filename):
    axioms = {}
    goal = None
    steps = []
    with open(filename, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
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
    return axioms, goal, steps
