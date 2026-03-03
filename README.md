# ✍️ HandCode Judge

A **LeetCode-style online judge** that accepts **handwritten Python code** — take a photo of your code written on paper, upload it, and the system will automatically grade it against test cases.

---

## 🚀 Features

- 📸 **Handwritten image upload** — drag & drop a photo of your code
- 🧾 **OCR powered by EasyOCR** — no external installation needed
- ⚙️ **Safe sandboxed execution** — isolated namespace + timeout per test case
- ✅ **Per-test-case results** — see exact input, expected, and actual output
- 🎨 **LeetCode-inspired dark UI** — clean, animated, professional design
- ⌨️ **Text paste mode** — also supports direct code input for quick testing

---

## 📋 Available Problems

| # | Problem | Function |
|---|---------|----------|
| 1 | Add Two Numbers | `def add(a, b)` |
| 2 | Factorial | `def factorial(n)` |
| 3 | Palindrome Check | `def is_palindrome(s)` |
| 4 | Fibonacci Number | `def fibonacci(n)` |
| 5 | Reverse a String | `def reverse_string(s)` |

---

## 🛠️ Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/AFSAL-AHMED/LEETCODE.git
cd LEETCODE
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

> ⚠️ **Note:** EasyOCR downloads a ~100MB language model on first run. This happens once automatically.

### 3. Run the app
```bash
python app.py
```

### 4. Open in browser
```
http://127.0.0.1:5000
```

---

## 🏗️ Project Structure

```
├── app.py           → Flask web server
├── judge.py         → Test case execution engine
├── ocr.py           → Image preprocessing + EasyOCR
├── problems.py      → Problem bank (add new problems here)
├── requirements.txt → Python dependencies
├── templates/
│   ├── index.html   → Upload & problem selection page
│   └── result.html  → Test results page
└── static/
    └── style.css    → Dark theme stylesheet
```

---

## ➕ Adding New Problems

Open `problems.py` and add a new entry to the `PROBLEMS` dictionary:

```python
"your_problem_id": {
    "id": "your_problem_id",
    "title": "Your Problem Title",
    "description": "Write a function ...",
    "function_name": "your_function",
    "parameters": ["param1", "param2"],
    "test_cases": [
        {"input": (arg1, arg2), "expected": result},
    ],
},
```

---

## 🧰 Tech Stack

- **Backend:** Python, Flask
- **OCR:** EasyOCR + OpenCV
- **Judge Engine:** Python `exec()` with sandboxed namespace & threading timeout
- **Frontend:** Vanilla HTML/CSS (no frameworks)

---

## 📄 License

MIT License — free to use and modify.
