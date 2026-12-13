from parser_ import load_proof_file
from checker import check_proof


filename = input("Назва файлу: ")
axioms, goal, steps = load_proof_file(filename)
check_proof(axioms, goal, steps)

