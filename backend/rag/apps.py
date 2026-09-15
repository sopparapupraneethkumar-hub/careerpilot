from django.apps import AppConfig

class RagConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'rag'

    def ready(self):
        # Initialize default career knowledge base on startup
        from rag.knowledge_base import initialize_career_knowledge
        try:
            initialize_career_knowledge()
        except Exception:
            pass
