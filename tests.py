from functions.run_python import run_python_file

def main():
    result_one = run_python_file("calculator", "main.py")
    print(f"{result_one}")
    result_two = run_python_file("calculator", "main.py", ["3 + 5"])
    print(f"{result_two}")
    result_three = run_python_file("calculator", "tests.py")
    print(f"{result_three}")
    result_four = run_python_file("calculator", "../main.py")
    print(f"{result_four}")
    result_five = run_python_file("calculator", "nonexistent.py")
    print(f"{result_five}")

if __name__ == "__main__":
    main()
