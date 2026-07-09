from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from common.models import AbsCreated


class Status(AbsCreated, models.Model):
    name = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Статус'
        verbose_name_plural = 'Статусы'

    def __str__(self):
        return self.name


class Type(AbsCreated, models.Model):
    name = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Тип'
        verbose_name_plural = 'Типы'

    def __str__(self):
        return self.name


class Category(AbsCreated, models.Model):
    type = models.ForeignKey(Type, on_delete=models.PROTECT, related_name='categories', verbose_name='Тип')
    name = models.CharField('Название', max_length=100)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        unique_together = ('type', 'name')

    def __str__(self):
        return self.name


class Subcategory(AbsCreated, models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='subcategories', verbose_name='Категория')
    name = models.CharField('Название', max_length=100)

    class Meta:
        verbose_name = 'Подкатегория'
        verbose_name_plural = 'Подкатегории'
        unique_together = ('category', 'name')

    def __str__(self):
        return self.name


class CashFlowRecord(AbsCreated, models.Model):
    date = models.DateField('Дата', default=timezone.now)
    status = models.ForeignKey(Status, on_delete=models.PROTECT, verbose_name='Статус')
    type = models.ForeignKey(Type, on_delete=models.PROTECT, verbose_name='Тип')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, verbose_name='Категория')
    subcategory = models.ForeignKey(Subcategory, on_delete=models.PROTECT, verbose_name='Подкатегория')
    amount = models.DecimalField(
        'Сумма', max_digits=12, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    comment = models.TextField('Комментарий', blank=True)

    class Meta:
        verbose_name = 'Запись ДДС'
        verbose_name_plural = 'Записи ДДС'
        ordering = ['-date', '-id']

    def clean(self):
        super().clean()
        if self.category_id and self.type_id and self.category.type_id != self.type_id:
            raise ValidationError({'category': 'Категория должна принадлежать выбранному типу.'})
        if self.subcategory_id and self.category_id and self.subcategory.category_id != self.category_id:
            raise ValidationError({'subcategory': 'Подкатегория должна принадлежать выбранной категории.'})

    def __str__(self):
        return f'{self.date} — {self.amount}'