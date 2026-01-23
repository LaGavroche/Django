from django.apps import AppConfig


class LibraryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'library'
    verbose_name = 'Gestion de Bibliothèque'

    def ready(self):
        import library.signals  # noqa
