"""
Чекер: іде по кроках доведення і для кожного кроку викликає правило.

check_proof(axioms, goal, steps) повертає (True або False, список рядків звіту).
Програма ніколи не падає з KeyError чи іншою помилкою:
кожна проблема перетворюється на зрозуміле повідомлення.
"""

from rules import RULES


def to_str(formula):
    """['->', 'P', 'Q'] -> '(-> P Q)' — щоб показувати формули в повідомленнях."""
    if isinstance(formula, str):
        return formula
    parts = []
    for part in formula:
        parts.append(to_str(part))
    return '(' + ' '.join(parts) + ')'


def check_axiom(formula, args, axioms):
    if len(args) != 1:
        return "після axiom має йти одна назва аксіоми"
    name = args[0]
    if name not in axioms:
        return f"аксіоми {name} немає"
    if axioms[name] != formula:
        return f"формула не збігається з аксіомою {name}: {to_str(axioms[name])}"
    return None


def check_step(step, proven, axioms):
    """Перевіряє один крок. None — правильно, інакше текст помилки."""
    num = step['num']
    rule = step['rule']
    formula = step['formula']

    if rule == 'axiom':
        return check_axiom(formula, step['args'], axioms)

    if rule not in RULES:
        known = ', '.join(['axiom'] + list(RULES))
        return f"невідоме правило '{rule}' (є: {known})"

    # посилання на рядки -> формули цих рядків
    cited = []
    for r in step['refs']:
        if r not in proven:
            if r >= num:
                return f"рядка {r} ще немає (посилатися можна лише на рядки вище)"
            return f"рядка {r} немає в доведенні"
        cited.append(proven[r])

    # правило могли написати з помилкою — програма все одно не має падати
    try:
        return RULES[rule](formula, cited, step['args'])
    except Exception as e:
        return f"внутрішня помилка в правилі {rule}: {e}"


def check_proof(axioms, goal, steps):
    report = []
    proven = {}

    for step in steps:
        num = step['num']
        error = check_step(step, proven, axioms)
        if error is not None:
            report.append(f"Помилка у кроці {num} ({step['rule']}): {error}")
            report.append(f"  формула: {to_str(step['formula'])}")
            report.append("")
            report.append("Доведення неправильне")
            return False, report
        proven[num] = step['formula']
        report.append(f"Крок {num} правильний: {to_str(step['formula'])}")

    last = steps[-1]['formula']
    if last != goal:
        report.append("")
        report.append(f"Останній рядок {to_str(last)} не збігається з метою {to_str(goal)}")
        report.append("Доведення неправильне")
        return False, report

    report.append("")
    report.append("Доведення правильне")
    return True, report
