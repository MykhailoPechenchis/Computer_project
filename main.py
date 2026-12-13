import argparse

from parser_ import load_proof_file
from checker import check_proof


RULES = ['axiom', 'mp', 'taut', 'refl', 'symm', 'trans',
         'inst', 'witness', 'gen', 'rewrite']

FORMAT_EXAMPLE = """Формат файлу:
AXIOM A1 (-> P Q)
AXIOM A2 P
GOAL Q
STEP 1 P RULE axiom A2
STEP 2 (-> P Q) RULE axiom A1
STEP 3 Q RULE mp 1 2"""


def make_parser():
    parser = argparse.ArgumentParser(
        description="Перевірка доведень у логіці першого порядку")
    parser.add_argument('file', nargs='?',
                        help="файл з доведенням (якщо не вказати, програма спитає назву)")
    parser.add_argument('--rules', action='store_true',
                        help="показати список правил і вийти")
    parser.add_argument('--format', action='store_true',
                        help="показати приклад формату файлу і вийти")
    return parser


def main():
    args = make_parser().parse_args()

    if args.rules:
        print("Правила: " + ', '.join(RULES))
        return
    if args.format:
        print(FORMAT_EXAMPLE)
        return

    filename = args.file
    if filename is None:
        filename = input("Назва файлу: ")

    try:
        axioms, goal, steps = load_proof_file(filename)
    except FileNotFoundError:
        print(f"Файл {filename} не знайдено")
        return

    check_proof(axioms, goal, steps)


if __name__ == '__main__':
    main()
