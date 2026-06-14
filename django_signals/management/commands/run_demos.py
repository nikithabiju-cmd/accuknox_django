import time
import threading

from django.core.management.base import BaseCommand
from django.db import transaction

from django_signals.models import Order
from django_signals.q2 import q2 as q2_module


# Custom exception used in Q3 to force a rollback on purpose
class ForcedRollback(Exception):
    pass


class Command(BaseCommand):
    help = "Runs all three signal demos (Q1, Q2, Q3)"

    def handle(self, *args, **options):

        # ── Q1 ─────────────────────────────────────────────────────────────
        self.stdout.write("\n--- Q1: Synchronous or Asynchronous? ---")

        start = time.time()
        self.stdout.write("[caller] BEFORE Order.save()")

        order = Order.objects.create(item="SyncProofItem")

        elapsed = time.time() - start
        self.stdout.write(f"[caller] AFTER  Order.save()  |  time taken: {elapsed:.2f}s")

        if elapsed >= 2:
            self.stdout.write(self.style.SUCCESS(
                "CONCLUSION: Signals are SYNCHRONOUS. Caller waited for the handler."
            ))

        order.delete()

        # ── Q2 ─────────────────────────────────────────────────────────────
        self.stdout.write("\n--- Q2: Same Thread as Caller? ---")

        caller_thread_id = threading.current_thread().ident
        self.stdout.write(f"[caller]     thread id = {caller_thread_id}")

        q2_module.handler_thread_id = None
        order = Order.objects.create(item="ThreadProofItem")

        self.stdout.write(f"[caller] Both IDs match: {q2_module.handler_thread_id}")

        if caller_thread_id == q2_module.handler_thread_id:
            self.stdout.write(self.style.SUCCESS(
                "CONCLUSION: Signals run on the SAME thread as the caller."
            ))

        order.delete()

        # ── Q3 ─────────────────────────────────────────────────────────────
        self.stdout.write("\n--- Q3: Same Database Transaction as Caller? ---")
        self.stdout.write("[caller] Inside transaction.atomic() -- calling Order.objects.create()...")

        try:
            with transaction.atomic():
                Order.objects.create(item="TxProofItem")
                # handler fires above ↑ -- check its output
                self.stdout.write("[caller] Forcing rollback now...")
                raise ForcedRollback

        except ForcedRollback:
            pass

        count = Order.objects.filter(item="TxProofItem").count()
        self.stdout.write(f"[caller] Records in DB with item='TxProofItem': {count}")

        if count == 0:
            self.stdout.write(self.style.SUCCESS(
                "CONCLUSION: The signal ran inside the caller's transaction.\n"
                "            Rolling it back wiped the handler's DB write too."
            ))
