from django.conf import settings


class TeacherDatabaseRouter:
    """Keep teacher records in the teacher project's existing database."""

    teacher_app = 'teachers'
    teacher_database = 'teachers'

    @classmethod
    def _shares_default_db(cls):
        default_cfg = settings.DATABASES.get('default', {})
        teacher_cfg = settings.DATABASES.get(cls.teacher_database, {})
        return (
            default_cfg.get('ENGINE') == teacher_cfg.get('ENGINE')
            and default_cfg.get('NAME') == teacher_cfg.get('NAME')
            and default_cfg.get('HOST') == teacher_cfg.get('HOST')
            and default_cfg.get('PORT') == teacher_cfg.get('PORT')
        )

    def db_for_read(self, model, **hints):
        if model._meta.app_label == self.teacher_app:
            return self.teacher_database
        return None

    def db_for_write(self, model, **hints):
        if model._meta.app_label == self.teacher_app:
            return self.teacher_database
        return None

    def allow_relation(self, obj1, obj2, **hints):
        if self.teacher_app in {obj1._meta.app_label, obj2._meta.app_label}:
            return obj1._state.db == obj2._state.db
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if self._shares_default_db():
            return db == 'default'
        if app_label == self.teacher_app:
            return db == self.teacher_database
        if db == self.teacher_database:
            return False
        return None
