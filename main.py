"""
Запуск:
    python main.py examples/ok_propositional.txt    доведення з файлу
    python main.py                                  ввід у терміналі (кінець — порожній рядок)

Формат вводу:
    AXIOM назва формула
    GOAL формула
    STEP номер формула RULE правило аргументи
Рядки, що починаються з #, — коментарі.
"""

import sys

from logic import parse_formula
from checker import check_proof


class InputError(Exception):
    """Помилка у вводі: line_no — номер рядка, де вона сталася."""

    def __init__(self, line_no, message):
        super().__init__(f"рядок {line_no}: {message}")


# ---------- читання рядків ----------

def read_from_file(path):
    with open(path, encoding='utf-8') as f:
        return f.read().split('\n')


def read_from_terminal():
    print("Вводьте рядки доведення. Коли закінчите — натисніть Enter на порожньому рядку:\n")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:          # кінець вводу без порожнього рядка — теж ок
            break
        if line.strip() == '':
            break
        lines.append(line)
    return lines


# ---------- розбір формул і аргументів ----------

def read_formula(text, line_no):
    """parse_formula Михайла + перевірка дужок, щоб програма не падала."""
    text = text.strip()
    if text == '':
        raise InputError(line_no, "порожня формула")

    depth = 0
    for i in range(len(text)):
        if text[i] == '(':
            depth += 1
        elif text[i] == ')':
            depth -= 1
        if depth < 0:
            raise InputError(line_no, "зайва дужка ')'")
        if depth == 0 and i < len(text) - 1 and text[i] == ')' and text[i + 1:].strip() != '':
            raise InputError(line_no, f"після формули зайвий текст: '{text[i + 1:].strip()}'")
    if depth > 0:
        raise InputError(line_no, "не вистачає дужки ')'")
    if not text.startswith('(') and len(text.split()) > 1:
        raise InputError(line_no, f"формулу з кількох слів треба взяти в дужки: ({text})")

    return parse_formula(text)


def split_args(text):
    """'1 x (S (S 0))' -> ['1', 'x', '(S (S 0))']: те, що в дужках, не розриваємо."""
    parts = []
    current = ''
    depth = 0
    for c in text:
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
        if c.isspace() and depth == 0:
            if current != '':
                parts.append(current)
                current = ''
        else:
            current += c
    if current != '':
        parts.append(current)
    return parts


def parse_step(line, line_no):
    """'STEP 2 (formula) RULE inst 1 x (S 0)' -> словник кроку."""
    if ' RULE ' not in line:
        raise InputError(line_no, "у кроці немає слова RULE")
    left, right = line.split(' RULE ', 1)

    left_parts = left.split(None, 2)          # ['STEP', '2', '(формула)']
    if len(left_parts) < 3:
        raise InputError(line_no, "крок має вигляд: STEP номер формула RULE правило ...")
    if not left_parts[1].isdigit():
        raise InputError(line_no, f"номер кроку має бути числом, а не '{left_parts[1]}'")

    words = split_args(right)
    if len(words) == 0:
        raise InputError(line_no, "після RULE немає назви правила")
    rule = words[0]
    rest = words[1:]

    # посилання на рядки — числа одразу після назви правила;
    # далі йдуть інші аргументи: змінні та терми
    refs = []
    j = 0
    if rule != 'axiom':
        while j < len(rest) and rest[j].isdigit():
            refs.append(int(rest[j]))
            j += 1

    args = []
    for a in rest[j:]:
        if a.startswith('('):
            args.append(read_formula(a, line_no))   # терм у дужках розбираємо
        else:
            args.append(a)                          # змінна, константа або назва аксіоми

    return {
        'num': int(left_parts[1]),
        'formula': read_formula(left_parts[2], line_no),
        'rule': rule,
        'refs': refs,
        'args': args,
        'line_no': line_no,
    }


def parse_input(lines):
    """Список рядків -> (axioms, goal, steps). Кидає InputError, якщо щось не так."""
    axioms = {}
    goal = None
    steps = []
    seen = []

    for i in range(len(lines)):
        line_no = i + 1
        line = lines[i].strip()
        if line == '' or line.startswith('#'):
            continue

        if line.startswith('AXIOM '):
            parts = line.split(None, 2)
            if len(parts) < 3:
                raise InputError(line_no, "аксіома має вигляд: AXIOM назва формула")
            if parts[1] in axioms:
                raise InputError(line_no, f"аксіома {parts[1]} вже оголошена")
            axioms[parts[1]] = read_formula(parts[2], line_no)

        elif line.startswith('GOAL '):
            if goal is not None:
                raise InputError(line_no, "GOAL має бути лише один")
            goal = read_formula(line[5:], line_no)

        elif line.startswith('STEP '):
            step = parse_step(line, line_no)
            if step['num'] in seen:
                raise InputError(line_no, f"крок {step['num']} уже був")
            seen.append(step['num'])
            steps.append(step)

        else:
            raise InputError(line_no, f"незрозумілий рядок: {line}")

    if goal is None:
        raise InputError(len(lines), "немає GOAL — що доводимо?")
    if len(steps) == 0:
        raise InputError(len(lines), "немає жодного кроку STEP")
    return axioms, goal, steps


def run(lines):
    """Перевіряє доведення з рядків. Повертає (True/False, звіт)."""
    try:
        axioms, goal, steps = parse_input(lines)
    except InputError as e:
        return False, [f"Помилка у вводі, {e}"]
    return check_proof(axioms, goal, steps)


def main():
    if len(sys.argv) > 1:
        try:
            lines = read_from_file(sys.argv[1])
        except FileNotFoundError:
            print(f"Файл {sys.argv[1]} не знайдено")
            sys.exit(1)
    else:
        lines = read_from_terminal()

    print("-" * 40)
    ok, report = run(lines)
    print('\n'.join(report))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
