# ─────────────────────────────────────────────────────────────────────────────
# QUESTION 3: By default, do Django signals run in the same database
#             transaction as the caller?
# ─────────────────────────────────────────────────────────────────────────────
#
# ANSWER: Yes — IF the caller is inside a transaction, the signal handler
#         runs inside that same transaction.
#
# The handler fires inline (remember: synchronous, same thread), so whatever
# database transaction is open at that moment is the one the handler shares.
#
# What is a database transaction?
# A transaction is like a "group save" — a bunch of database operations
# treated as one unit. Either ALL of them succeed (commit), or if anything
# goes wrong, ALL of them are undone (rollback). It's an all-or-nothing deal.
#
# So what happens with signals?
# If the caller wraps its code in transaction.atomic() and the signal fires
# during that block, the handler is part of that same atomic block.
# This means: if the transaction rolls back (due to an exception or manual
# rollback), any database writes the handler did are ALSO undone.
#
# Django has a flag called connection.in_atomic_block that is True whenever
# you are currently inside an open transaction. We check this inside the
# handler to confirm it's sharing the caller's transaction.
#
# Important note:
# If you DON'T use transaction.atomic() in the caller, Django's default
# behavior (AUTOCOMMIT mode) commits each SQL statement immediately.
# In that case, the handler runs after the commit has already happened
# for that save, but it still runs within the same execution context.
# The interesting case — and the one worth proving — is when atomic() is used.
#
# ─────────────────────────────────────────────────────────────────────────────
# HOW THIS PROOF WORKS (two steps):
# ─────────────────────────────────────────────────────────────────────────────
#
# Step 1 — Check connection.in_atomic_block inside the handler:
#   If the caller wrapped the save in transaction.atomic(), and we see
#   in_atomic_block = True inside the handler, it means the handler is
#   currently inside that open transaction.
#
# Step 2 — Force a rollback and check the database:
#   After the handler runs, we raise an exception inside the atomic block.
#   This causes everything in that block to be rolled back.
#   We then check: does the Order record exist in the database?
#   If count == 0, the record was rolled back — proving the handler's
#   save and the caller's save were part of the same transaction.
#
# ─────────────────────────────────────────────────────────────────────────────
# EXPECTED OUTPUT:
# ─────────────────────────────────────────────────────────────────────────────
#
#   --- Q3: Same Database Transaction as Caller? ---
#   [caller] Inside transaction.atomic() -- calling Order.objects.create()...
#   [q3 handler] connection.in_atomic_block = True
#   [q3 handler] We are inside the caller's open transaction!
#   [caller] Forcing rollback now...
#   [caller] Records in DB with item='TxProofItem': 0
#   CONCLUSION: The signal ran inside the caller's transaction.
#               Rolling it back wiped the handler's DB write too.
#
# ─────────────────────────────────────────────────────────────────────────────

from django.db import connection
from django.db.models.signals import post_save
from django.dispatch import receiver

from django_signals.models import Order


@receiver(post_save, sender=Order)
def q3_handler(sender, instance, created, **kwargs):
    if not created:
        return

    # Check if we are currently inside an open database transaction.
    # Django sets this to True when we are inside a transaction.atomic() block.
    in_transaction = connection.in_atomic_block
    print(f"[q3 handler] connection.in_atomic_block = {in_transaction}")

    if in_transaction:
        print("[q3 handler] We are inside the caller's open transaction!")
    else:
        print("[q3 handler] No active transaction found.")
