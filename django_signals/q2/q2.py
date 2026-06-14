# ─────────────────────────────────────────────────────────────────────────────
# QUESTION 2: Do Django signals run in the same thread as the caller?
# ─────────────────────────────────────────────────────────────────────────────
#
# ANSWER: Yes. The signal handler runs on the exact same thread as the
#         code that triggered the signal.
#
# This makes total sense once you understand Q1 — since signals are
# synchronous (they run inline, not in the background), there is no point
# where Django creates a new thread to run the handler. It just calls the
# handler function directly, right there, on the current thread.
#
# Why does this matter?
# Every thread in a program has a unique ID number (like a fingerprint).
# Python gives us threading.current_thread().ident to read that ID.
# If we capture the thread ID both in the caller AND inside the handler,
# and they match — that proves they're on the same thread.
#
# A real-world consequence of this:
# If your signal handler makes a slow network call or a heavy database
# query, it will slow down the entire request because they share the
# same thread. The request cannot respond to the user until the handler
# finishes. This is a very common performance mistake with signals.
#
# ─────────────────────────────────────────────────────────────────────────────
# HOW THIS PROOF WORKS:
# ─────────────────────────────────────────────────────────────────────────────
#
# We use threading.current_thread().ident in two places:
#   1. Inside this signal handler — we store it in a module-level variable
#      called 'handler_thread_id' so the management command can read it later.
#   2. In the management command (caller) — we capture it before the save.
#
# After the save completes, we compare both IDs.
# If they are equal → same thread → proven.
#
# ─────────────────────────────────────────────────────────────────────────────
# EXPECTED OUTPUT:
# ─────────────────────────────────────────────────────────────────────────────
#
#   --- Q2: Same Thread as Caller? ---
#   [caller]     thread id = 12345
#   [q2 handler] thread id = 12345
#   [caller] Both IDs match: 12345
#   CONCLUSION: Signals run on the SAME thread as the caller.
#
# (The actual number will differ each run, but both will always be identical.)
#
# ─────────────────────────────────────────────────────────────────────────────

import threading

from django.db.models.signals import post_save
from django.dispatch import receiver

from django_signals.models import Order


# We store the thread id seen inside the handler here so the
# management command can read it after the save call returns.
handler_thread_id = None


@receiver(post_save, sender=Order)
def q2_handler(sender, instance, created, **kwargs):
    global handler_thread_id

    if not created:
        return

    # Capture the thread id from inside the signal handler
    handler_thread_id = threading.current_thread().ident
    print(f"[q2 handler] thread id = {handler_thread_id}")
