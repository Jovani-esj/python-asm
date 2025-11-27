import sys
import os
import re

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.main_translator import translate

def verify_problem1():
    print("Verifying Problem 1...")
    with open('tests/problem1_student.py', 'r') as f:
        code = f.read()
    intermediate, asm = translate(code)
    print("--- Intermediate Code ---")
    print(intermediate)
    print("--- Assembly Code ---")
    print(asm)
    print("---------------------")
    
    if "idiv" in asm and "promedio" in asm:
        print("PASS: Problem 1 contains division and variable 'promedio'")
    else:
        print("FAIL: Problem 1 missing division or variable")
        print(asm)

def verify_problem2():
    print("\nVerifying Problem 2...")
    with open('tests/problem2_inventory.py', 'r') as f:
        code = f.read()
    _, asm = translate(code)
    
    if "cmp" in asm and ("jl" in asm or "jge" in asm or "setl" in asm) and "Alerta: Stock bajo" in asm:
        print("PASS: Problem 2 contains comparison, jump/set, and string literal")
    else:
        print("FAIL: Problem 2 missing logic")
        print(asm)

def verify_problem3():
    print("\nVerifying Problem 3...")
    with open('tests/problem3_strings.py', 'r') as f:
        code = f.read()
    _, asm = translate(code)
    
    if "Hola Mundo" in asm and "call print_string" in asm:
        print("PASS: Problem 3 contains string literal and print_string call")
    else:
        print("FAIL: Problem 3 missing string logic")
        print(asm)

def verify_problem4():
    print("\nVerifying Problem 4...")
    with open('tests/problem4_factorial.py', 'r') as f:
        code = f.read()
    _, asm = translate(code)
    
    if "call factorial" in asm and "imul" in asm:
        print("PASS: Problem 4 contains recursive call and multiplication")
    else:
        print("FAIL: Problem 4 missing recursion logic")
        print(asm)

if __name__ == "__main__":
    try:
        verify_problem1()
        verify_problem2()
        verify_problem3()
        verify_problem4()
    except Exception as e:
        print(f"An error occurred: {e}")
