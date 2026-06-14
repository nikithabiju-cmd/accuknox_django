from django.apps import AppConfig


class DjangoSignalsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'django_signals'

    def ready(self):
        # Import each signal file so the @receiver decorators get registered.
        # The actual explanations and logic live inside each q file below.
        import django_signals.q1.q1  # noqa
        import django_signals.q2.q2  # noqa
        import django_signals.q3.q3  # noqa
