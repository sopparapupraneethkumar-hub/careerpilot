from django.apps import AppConfig

class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        # Initialize database indexes on startup
        from core.database import init_db_indexes
        try:
            init_db_indexes()
        except Exception:
            pass
