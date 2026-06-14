# ─────────────────────────────────────────────────────────────────────────────
# QUESTION 1: By default, are Django signals executed synchronously
#             or asynchronously?
# ─────────────────────────────────────────────────────────────────────────────
#
# ANSWER: Synchronous.
#
# When a signal fires, Django immediately calls every function that is
# connected/listening to that signal, one after the other, in the same
# flow of code. The original code that triggered the signal just sits there
# waiting until ALL the handlers finish running. Only then does it continue.
#
# Think of it like a phone call — you can't hang up until the other person
# is done talking. It's not like sending a WhatsApp message where you send
# it and move on (that would be async).
#
# Django's signal dispatcher (Signal.send) is literally just a for-loop that
# calls each receiver function. There is no threading, no async, no background
# scheduling happening behind the scenes by default.
#
# ─────────────────────────────────────────────────────────────────────────────
# HOW THIS PROOF WORKS:
# ─────────────────────────────────────────────────────────────────────────────
#
# We connect a receiver to the post_save signal of our Order model.
# Inside that receiver, we call time.sleep(2) — meaning the handler
# deliberately does nothing for 2 seconds.
#
# In the run_demos management command we:
#   1. Record the time just before Order.objects.create() is called.
#   2. Call Order.objects.create()  -- this triggers post_save.
#   3. Record the time just after.
#
# If signals were ASYNC:
#   The handler would run in the background and the create() call would
#   return almost immediately. Total elapsed time would be ~0 seconds.
#
# If signals are SYNC (which they are):
#   The create() call blocks until the handler finishes sleeping.
#   Total elapsed time will be ~2 seconds.
#
# ─────────────────────────────────────────────────────────────────────────────
# EXPECTED OUTPUT (when run_demos command is executed):
# ─────────────────────────────────────────────────────────────────────────────
#
#   --- Q1: Synchronous or Asynchronous? ---
#   [caller] BEFORE Order.save()
#   [q1 handler] Signal fired -- sleeping 2 seconds now...
#   [q1 handler] Done sleeping.
#   [caller] AFTER  Order.save()  |  time taken: 2.01s
#   CONCLUSION: Signals are SYNCHRONOUS. Caller waited for the handler.
#
# ─────────────────────────────────────────────────────────────────────────────

import time

from django.db.models.signals import post_save
from django.dispatch import receiver

from django_signals.models import Order


@receiver(post_save, sender=Order)
def q1_handler(sender, instance, created, **kwargs):
    # We only care about newly created objects, not updates
    if not created:
        return

    print("[q1 handler] Signal fired -- sleeping 2 seconds now...")
    time.sleep(2)
    print("[q1 handler] Done sleeping.")
