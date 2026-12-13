def substitute(formula, var, term):
    if isinstance(formula, str):
        if formula == var:
            return term
        return formula
    if formula[0] in ('forall', 'exists') and formula[1] == var:
        return formula
    result = [formula[0]]
    for part in formula[1:]:
        result.append(substitute(part, var, term))
    return result



def replace_subterm(formula, old, new):
    if formula == old:
        return new
    if isinstance(formula, str):
        return formula
    result = [formula[0]]
    for part in formula[1:]:
        result.append(replace_subterm(part, old, new))
    return result


def is_free(formula, var):
    if isinstance(formula, str):
        return formula == var
    if formula[0] in ('forall', 'exists') and formula[1] == var:
        return False
    for part in formula[1:]:
        if is_free(part, var):
            return True
    return False


def has_var(formula):
    return is_free(formula, 'x') or is_free(formula, 'y') or is_free(formula, 'z')


