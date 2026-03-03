# ─────────────────────────────────────────────
#  Problem Bank — add new problems here
# ─────────────────────────────────────────────
# Each problem needs:
#   id           : unique string key
#   title        : display name
#   description  : shown to user on the UI
#   function_name: the function the user must define
#   parameters   : list of parameter names (for display)
#   test_cases   : list of {input: tuple, expected: any}

PROBLEMS = {
    "add_two_numbers": {
        "id": "add_two_numbers",
        "title": "Add Two Numbers",
        "description": (
            "Write a function add(a, b) that returns the sum of two numbers.\n\n"
            "Example:\n"
            "  add(2, 3)  → 5\n"
            "  add(-1, 1) → 0"
        ),
        "function_name": "add",
        "parameters": ["a", "b"],
        "test_cases": [
            {"input": (2, 3),    "expected": 5},
            {"input": (10, 20),  "expected": 30},
            {"input": (-1, 1),   "expected": 0},
            {"input": (0, 0),    "expected": 0},
            {"input": (100, -50),"expected": 50},
        ],
    },

    "factorial": {
        "id": "factorial",
        "title": "Factorial",
        "description": (
            "Write a function factorial(n) that returns n! (n factorial).\n\n"
            "Example:\n"
            "  factorial(5) → 120\n"
            "  factorial(0) → 1"
        ),
        "function_name": "factorial",
        "parameters": ["n"],
        "test_cases": [
            {"input": (0,),  "expected": 1},
            {"input": (1,),  "expected": 1},
            {"input": (5,),  "expected": 120},
            {"input": (6,),  "expected": 720},
            {"input": (10,), "expected": 3628800},
        ],
    },

    "is_palindrome": {
        "id": "is_palindrome",
        "title": "Palindrome Check",
        "description": (
            "Write a function is_palindrome(s) that returns True if the string s\n"
            "is a palindrome, False otherwise. Ignore case.\n\n"
            "Example:\n"
            '  is_palindrome("racecar") → True\n'
            '  is_palindrome("hello")   → False'
        ),
        "function_name": "is_palindrome",
        "parameters": ["s"],
        "test_cases": [
            {"input": ("racecar",), "expected": True},
            {"input": ("hello",),   "expected": False},
            {"input": ("Madam",),   "expected": True},
            {"input": ("",),        "expected": True},
            {"input": ("abcba",),   "expected": True},
        ],
    },

    "fibonacci": {
        "id": "fibonacci",
        "title": "Fibonacci Number",
        "description": (
            "Write a function fibonacci(n) that returns the nth Fibonacci number.\n"
            "fibonacci(0)=0, fibonacci(1)=1, fibonacci(2)=1, ...\n\n"
            "Example:\n"
            "  fibonacci(6) → 8"
        ),
        "function_name": "fibonacci",
        "parameters": ["n"],
        "test_cases": [
            {"input": (0,),  "expected": 0},
            {"input": (1,),  "expected": 1},
            {"input": (5,),  "expected": 5},
            {"input": (6,),  "expected": 8},
            {"input": (10,), "expected": 55},
        ],
    },

    "reverse_string": {
        "id": "reverse_string",
        "title": "Reverse a String",
        "description": (
            "Write a function reverse_string(s) that returns the string reversed.\n\n"
            "Example:\n"
            '  reverse_string("hello") → "olleh"\n'
            '  reverse_string("abc")   → "cba"'
        ),
        "function_name": "reverse_string",
        "parameters": ["s"],
        "test_cases": [
            {"input": ("hello",),   "expected": "olleh"},
            {"input": ("abc",),     "expected": "cba"},
            {"input": ("",),        "expected": ""},
            {"input": ("a",),       "expected": "a"},
            {"input": ("Python",),  "expected": "nohtyP"},
        ],
    },
}


def get_problem(problem_id: str) -> dict | None:
    return PROBLEMS.get(problem_id)


def all_problems() -> list[dict]:
    """Return a lightweight list (id + title only) for the problem selector."""
    return [{"id": p["id"], "title": p["title"]} for p in PROBLEMS.values()]
