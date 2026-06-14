# accuknoz

A Django project submitted as part of a selection assignment.

## What's inside

### 1. `django_signals/` — Django Signals (Q1, Q2, Q3)

Each question has its own subfolder with a Python file.
The explanation is written as comments at the top of the file, followed by the actual code.

| Folder | Question |
|--------|----------|
| `q1/q1.py` | Are Django signals synchronous or asynchronous by default? |
| `q2/q2.py` | Do Django signals run in the same thread as the caller? |
| `q3/q3.py` | Do Django signals run in the same database transaction as the caller? |

To run the live proof for all three:
```
python manage.py run_demos
```

### 2. `django_custom_classes/` — Custom Classes in Python

**File:** `rectangle.py`

Contains a `Rectangle` class that:
- Takes `length: int` and `width: int` on init
- Is iterable — you can use it in a `for` loop
- When iterated, yields `{'length': value}` first, then `{'width': value}`

```python
r = Rectangle(10, 5)
for dimension in r:
    print(dimension)
# {'length': 10}
# {'width': 5}
```

## Setup

```bash
pip install django
python manage.py migrate
python manage.py run_demos
```
