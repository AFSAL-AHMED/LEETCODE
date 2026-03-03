"""
judge.py — Safely executes user-submitted Python code and
           evaluates it against the problem's test cases.
"""

import threading
import traceback
from problems import get_problem


# ─────────────────────────────────────────────
#  Syntax Validation
# ─────────────────────────────────────────────

def validate_syntax(code: str) -> tuple[bool, str]:
    """
    Check that the code is valid Python.
    Returns (True, "") on success or (False, error_message) on failure.
    """
    try:
        compile(code, "<submitted>", "exec")
        return True, ""
    except SyntaxError as e:
        msg = f"SyntaxError on line {e.lineno}: {e.msg}"
        return False, msg
    except Exception as e:
        return False, str(e)


# ─────────────────────────────────────────────
#  Safe Execution with Timeout
# ─────────────────────────────────────────────

class _TimeoutException(Exception):
    pass


def _exec_with_timeout(code: str, namespace: dict, timeout: float = 5.0):
    """
    Run exec(code) in `namespace` with a wall-clock timeout.
    Raises _TimeoutException if it takes too long.
    """
    error_container = [None]
    finished = threading.Event()

    def target():
        try:
            exec(code, namespace)          # nosec — sandboxed namespace
        except Exception as exc:
            error_container[0] = exc
        finally:
            finished.set()

    t = threading.Thread(target=target, daemon=True)
    t.start()
    completed = finished.wait(timeout=timeout)

    if not completed:
        raise _TimeoutException(f"Time limit exceeded ({timeout}s)")

    if error_container[0] is not None:
        raise error_container[0]


# ─────────────────────────────────────────────
#  Test-Case Runner
# ─────────────────────────────────────────────

_SAFE_BUILTINS = {
    # Allow only safe built-ins — prevents os/sys access
    "abs": abs, "all": all, "any": any, "bool": bool,
    "dict": dict, "divmod": divmod, "enumerate": enumerate,
    "filter": filter, "float": float, "int": int, "isinstance": isinstance,
    "len": len, "list": list, "map": map, "max": max, "min": min,
    "print": print, "range": range, "reversed": reversed, "round": round,
    "set": set, "slice": slice, "sorted": sorted, "str": str, "sum": sum,
    "tuple": tuple, "type": type, "zip": zip,
    "True": True, "False": False, "None": None,
    "__build_class__": __build_class__,   # needed for 'class' definitions
    "__name__": "__main__",
}


def run_test_cases(code: str, problem_id: str, timeout: float = 5.0) -> dict:
    """
    Execute `code` against all test cases for the given problem.

    Returns:
    {
        "problem":   { id, title, ... },
        "code":      <submitted code string>,
        "results": [
            {
                "case_num":  1,
                "input":     "(2, 3)",
                "expected":  5,
                "actual":    5,
                "status":    "passed" | "failed" | "error" | "timeout",
                "error_msg": "",
            },
            ...
        ],
        "summary": {
            "total": 5,
            "passed": 4,
            "failed": 1,
        }
    }
    """
    problem = get_problem(problem_id)
    if problem is None:
        raise ValueError(f"Unknown problem id: {problem_id}")

    func_name  = problem["function_name"]
    test_cases = problem["test_cases"]
    results    = []

    # ── Load the user's code once into a shared namespace ──
    namespace = {"__builtins__": _SAFE_BUILTINS}
    try:
        _exec_with_timeout(code, namespace, timeout=timeout)
    except _TimeoutException as e:
        # If even loading the code times out, every test case fails
        for i, tc in enumerate(test_cases, 1):
            results.append({
                "case_num":  i,
                "input":     str(tc["input"]),
                "expected":  tc["expected"],
                "actual":    None,
                "status":    "timeout",
                "error_msg": str(e),
            })
        return _build_response(problem, code, results)
    except Exception as e:
        for i, tc in enumerate(test_cases, 1):
            results.append({
                "case_num":  i,
                "input":     str(tc["input"]),
                "expected":  tc["expected"],
                "actual":    None,
                "status":    "error",
                "error_msg": traceback.format_exc(),
            })
        return _build_response(problem, code, results)

    # ── Check the required function exists ──
    user_func = namespace.get(func_name)
    if user_func is None or not callable(user_func):
        for i, tc in enumerate(test_cases, 1):
            results.append({
                "case_num":  i,
                "input":     str(tc["input"]),
                "expected":  tc["expected"],
                "actual":    None,
                "status":    "error",
                "error_msg": (
                    f"Function '{func_name}' not found in your code.\n"
                    f"Make sure you define: def {func_name}(...)"
                ),
            })
        return _build_response(problem, code, results)

    # ── Run each test case ──
    for i, tc in enumerate(test_cases, 1):
        inp      = tc["input"]
        expected = tc["expected"]
        result_container = [None]
        error_container  = [None]

        def run_case(fn=user_func, args=inp, rc=result_container, ec=error_container):
            try:
                rc[0] = fn(*args)
            except Exception as exc:
                ec[0] = exc

        t = threading.Thread(target=run_case, daemon=True)
        t.start()
        completed = threading.Event()

        # reuse timeout logic inline
        t.join(timeout=timeout)

        if t.is_alive():
            results.append({
                "case_num":  i,
                "input":     str(inp),
                "expected":  expected,
                "actual":    None,
                "status":    "timeout",
                "error_msg": f"Took longer than {timeout}s",
            })
            continue

        if error_container[0] is not None:
            results.append({
                "case_num":  i,
                "input":     str(inp),
                "expected":  expected,
                "actual":    None,
                "status":    "error",
                "error_msg": str(error_container[0]),
            })
            continue

        actual = result_container[0]
        passed = (actual == expected)
        results.append({
            "case_num":  i,
            "input":     str(inp),
            "expected":  expected,
            "actual":    actual,
            "status":    "passed" if passed else "failed",
            "error_msg": "",
        })

    return _build_response(problem, code, results)


def _build_response(problem, code, results):
    total  = len(results)
    passed = sum(1 for r in results if r["status"] == "passed")
    return {
        "problem": problem,
        "code":    code,
        "results": results,
        "summary": {
            "total":  total,
            "passed": passed,
            "failed": total - passed,
        },
    }


# ─── Self-test ────────────────────────────────
if __name__ == "__main__":
    correct_code = "def add(a, b):\n    return a + b\n"
    wrong_code   = "def add(a, b):\n    return a - b\n"

    print("=== Correct solution ===")
    out = run_test_cases(correct_code, "add_two_numbers")
    for r in out["results"]:
        print(f"  TC{r['case_num']}: {r['status']}  | got {r['actual']}, expected {r['expected']}")
    print(f"  → {out['summary']['passed']}/{out['summary']['total']} passed\n")

    print("=== Wrong solution ===")
    out = run_test_cases(wrong_code, "add_two_numbers")
    for r in out["results"]:
        print(f"  TC{r['case_num']}: {r['status']}  | got {r['actual']}, expected {r['expected']}")
    print(f"  → {out['summary']['passed']}/{out['summary']['total']} passed")
