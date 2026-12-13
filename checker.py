from parser_ import parse_formula
from truth_table import get_atoms, evaluate, make_truth_table
from fol_tools import substitute, replace_subterm, is_free, has_var


def check_proof(axioms, goal, steps):
    proven = {}
    for num, formula, rule, args in steps:
        ok = False
        if rule == 'axiom':
            name = args[0]
            if name in axioms and axioms[name] == formula:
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
            atoms = get_atoms(formula)
            for f in cited:
                atoms = atoms | get_atoms(f)
            ok = True
            for vals in make_truth_table(list(atoms)):
                all_true = True
                for f in cited:
                    if not evaluate(f, vals):
                        all_true = False
                if all_true and not evaluate(formula, vals):
                    ok = False
        elif rule == 'refl':
            if formula[0] == '=' and formula[1] == formula[2]:
                ok = True
        elif rule == 'symm':
            f1 = proven[int(args[0])]
            if f1[0] == '=' and formula == ['=', f1[2], f1[1]]:
                ok = True
        elif rule == 'trans':
            f1 = proven[int(args[0])]
            f2 = proven[int(args[1])]
            if f1[0] == '=' and f2[0] == '=' and f1[2] == f2[1]:
                if formula == ['=', f1[1], f2[2]]:
                    ok = True
        elif rule == 'inst':
            f1 = proven[int(args[0])]
            term = parse_formula(" ".join(args[1:]))
            if f1[0] == 'forall' and not has_var(term):
                if substitute(f1[2], f1[1], term) == formula:
                    ok = True
        elif rule == 'witness':
            f1 = proven[int(args[0])]
            term = parse_formula(" ".join(args[1:]))
            if formula[0] == 'exists' and not has_var(term):
                if substitute(formula[2], formula[1], term) == f1:
                    ok = True
        elif rule == 'gen':
            f1 = proven[int(args[0])]
            if formula[0] == 'forall' and formula[2] == f1:
                ok = True
                for name in axioms:
                    if is_free(axioms[name], formula[1]):
                        ok = False
        elif rule == 'rewrite':
            eq = proven[int(args[0])]
            old_line = proven[int(args[1])]
            if eq[0] == '=' and not has_var(eq):
                if replace_subterm(old_line, eq[1], eq[2]) == formula:
                    ok = True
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

