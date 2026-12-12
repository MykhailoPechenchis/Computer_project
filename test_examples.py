"""
Тести. Запуск з кореня проєкту:  python -m pytest

Головне правило: кожен файл examples/ok_* має проходити,
кожен examples/bad_* — давати «неправильно».
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from main import run, split_args, parse_step, InputError   # noqa: E402

EXAMPLES = os.path.join(ROOT, 'examples')


def run_file(name):
    with open(os.path.join(EXAMPLES, name), encoding='utf-8') as f:
        return run(f.read().split('\n'))


def test_all_examples():
    names = sorted(os.listdir(EXAMPLES))
    assert len(names) > 0
    for name in names:
        ok, report = run_file(name)
        expected = name.startswith('ok_')
        assert ok == expected, name + '\n' + '\n'.join(report)


def test_split_args_keeps_terms_together():
    assert split_args('inst 1 x (S (S 0))') == ['inst', '1', 'x', '(S (S 0))']
    assert split_args('mp 4 3') == ['mp', '4', '3']


def test_parse_step_refs_and_args():
    step = parse_step('STEP 2 (= x x) RULE inst 1 x (S 0)', 1)
    assert step['num'] == 2
    assert step['rule'] == 'inst'
    assert step['refs'] == [1]
    assert step['args'] == ['x', ['S', '0']]


def test_term_zero_is_not_a_reference():
    step = parse_step('STEP 4 (= x x) RULE inst 2 y 0', 1)
    assert step['refs'] == [2]
    assert step['args'] == ['y', '0']


def test_future_reference_message():
    ok, report = run_file('bad_future_ref.txt')
    assert not ok
    assert 'рядка 2 ще немає' in report[0]


def test_no_goal():
    ok, report = run(['AXIOM A P', 'STEP 1 P RULE axiom A'])
    assert not ok
    assert 'GOAL' in report[0]


def test_parse_step_without_rule():
    try:
        parse_step('STEP 1 P axiom A', 7)
        assert False, 'мала бути помилка'
    except InputError as e:
        assert 'рядок 7' in str(e)
