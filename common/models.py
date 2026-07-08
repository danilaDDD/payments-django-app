from django.db import models


class AbsCreated(models.Model):
    created = models.DateTimeField('Создано', auto_now_add=True)
    updated = models.DateTimeField('Изменено', auto_now=True)

    class Meta:
        abstract = True
