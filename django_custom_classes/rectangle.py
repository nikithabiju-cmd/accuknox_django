# ─────────────────────────────────────────────────────────────────────────────
# TOPIC: Custom Classes in Python
#
# TASK: Create a Rectangle class where:
#   - You need to provide length (int) and width (int) when creating it
#   - You should be able to loop over (iterate) an instance of it
#   - When looping, you get {'length': <value>} first, then {'width': <value>}
# ─────────────────────────────────────────────────────────────────────────────
#
# WHAT DOES "ITERABLE" MEAN?
#
# In Python, something is iterable if you can use it in a for loop.
# Lists, tuples, strings — they are all iterable. But a plain custom class
# is NOT iterable by default. If you try to do:
#
#   for x in SomeObject():
#       print(x)
#
# Python will throw a TypeError saying the object is not iterable.
#
# TO MAKE A CLASS ITERABLE, we need to define the __iter__ method.
# Python calls __iter__ when it sees a for loop. Whatever __iter__ yields/
# returns is what the loop gets on each iteration.
#
# ─────────────────────────────────────────────────────────────────────────────
# THE __iter__ METHOD:
# ─────────────────────────────────────────────────────────────────────────────
#
# __iter__ is a special (dunder) method in Python.
# The simplest way to implement it is using the 'yield' keyword,
# which makes the function a "generator".
#
# A generator produces values one at a time, pausing between each one.
# So when we write:
#
#   def __iter__(self):
#       yield {'length': self.length}
#       yield {'width': self.width}
#
# The first time the for loop asks for a value → we get {'length': ...}
# The second time                               → we get {'width': ...}
# The third time                               → StopIteration, loop ends
#
# We do NOT need to define __next__ separately. Using 'yield' inside
# __iter__ automatically handles all of that for us.
#
# ─────────────────────────────────────────────────────────────────────────────
# EXPECTED OUTPUT:
# ─────────────────────────────────────────────────────────────────────────────
#
#   r = Rectangle(10, 5)
#
#   for dimension in r:
#       print(dimension)
#
#   # {'length': 10}
#   # {'width': 5}
#
#   print(list(Rectangle(7, 3)))
#   # [{'length': 7}, {'width': 3}]
#
# ─────────────────────────────────────────────────────────────────────────────


class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}
