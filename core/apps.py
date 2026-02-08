from django.apps import AppConfig
from django.db.models.signals import post_migrate


class CoreConfig(AppConfig):
    name = "core"

    def ready(self):
        from core.processors import start_workers
        from core.shutdown import register_shutdown_signals

        # Start workers only after migrations & app loading are done

        post_migrate.connect(
            lambda **kwargs: (
                start_workers(),
                register_shutdown_signals()
            ),
            sender=self,
        )