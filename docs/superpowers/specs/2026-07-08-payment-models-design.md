# Payment (ДДС) models design

## Purpose

Add the data models backing ДДС (cash flow) record-keeping in the `pay` app:
extensible reference data (Status, Type, Category, Subcategory) and the main
record model, per the task spec's field list and business rules.

## Scope

In scope:
- `Status`, `Type`, `Category`, `Subcategory` models (extensible reference
  data, editable later via a dedicated management UI).
- `CashFlowRecord` model — the ДДС entry itself.
- Admin registration for all five models (list display/filters), so they're
  usable via `/admin/` immediately.
- One migration creating all five tables.

Out of scope (future work):
- The records list page (table + filters) and create/edit forms.
- The dedicated reference-data management pages (add/edit/delete
  Status/Type/Category/Subcategory with dependency wiring in the UI).
- Category/subcategory cascading `<select>` behavior in a form (JS or
  dynamic filtering) — this is a form/UI concern, not a model concern.

## Models

```python
class Status(models.Model):
    name = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Статус'
        verbose_name_plural = 'Статусы'

    def __str__(self):
        return self.name


class Type(models.Model):
    name = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Тип'
        verbose_name_plural = 'Типы'

    def __str__(self):
        return self.name


class Category(models.Model):
    type = models.ForeignKey(Type, on_delete=models.PROTECT, related_name='categories', verbose_name='Тип')
    name = models.CharField('Название', max_length=100)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        unique_together = ('type', 'name')

    def __str__(self):
        return self.name


class Subcategory(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='subcategories', verbose_name='Категория')
    name = models.CharField('Название', max_length=100)

    class Meta:
        verbose_name = 'Подкатегория'
        verbose_name_plural = 'Подкатегории'
        unique_together = ('category', 'name')

    def __str__(self):
        return self.name


class CashFlowRecord(models.Model):
    date = models.DateField('Дата', default=timezone.now)
    status = models.ForeignKey(Status, on_delete=models.PROTECT, verbose_name='Статус')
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
        if self.subcategory_id and self.category_id and self.subcategory.category_id != self.category_id:
            raise ValidationError({'subcategory': 'Подкатегория должна принадлежать выбранной категории.'})

    def __str__(self):
        return f'{self.date} — {self.amount}'
```

## Design decisions

- **No separate `type` field on `CashFlowRecord`.** Every `Category` belongs
  to exactly one `Type`, so `Type` is derived via `category.type` rather than
  stored redundantly. This removes the possibility of `record.type` and
  `record.category.type` disagreeing. Filtering by type is
  `category__type=...`, which Django handles as a plain join — no extra
  query complexity.
- **`on_delete=models.PROTECT` everywhere.** Deleting a `Type`, `Category`,
  `Subcategory`, or `Status` that's still referenced (by child
  categories/subcategories, or by existing records) raises `ProtectedError`
  instead of silently cascading. Reference-data deletion is a later UI
  concern; the model layer just refuses to orphan/corrupt data.
- **Required fields:** `status`, `category`, `subcategory`, `amount` (all
  `blank=False`, the Django default). `comment` is `blank=True`. The task
  spec's validation section only calls out amount/type/category/subcategory
  as required and doesn't mention `status` — treated as an omission, since
  `status` is listed as a core field alongside date/type/category in the
  spec's field list. `date` always has a value (defaults to today) so
  required/optional doesn't apply to it the same way.
- **`clean()` enforces the category/subcategory dependency** (subcategory
  must belong to the selected category) as server-side validation. This is
  defense-in-depth — the eventual form will also filter the subcategory
  choices by the selected category so users can't pick an invalid pair in
  the first place.
- **`unique_together` on `Category` and `Subcategory`** prevents duplicate
  names within the same parent (e.g. two "VPS" subcategories under
  "Инфраструктура"), while still allowing the same name under different
  parents.

## Admin

Register all five models in `pay/admin.py`:
- `Status`, `Type`: plain `list_display = ('name',)`.
- `Category`: `list_display = ('name', 'type')`, `list_filter = ('type',)`.
- `Subcategory`: `list_display = ('name', 'category')`, `list_filter =
  ('category',)`.
- `CashFlowRecord`: `list_display = ('date', 'status', 'category',
  'subcategory', 'amount')`, `list_filter = ('status', 'category__type',
  'category', 'subcategory')`, `date_hierarchy = 'date'`.

This makes the models usable and testable via `/admin/` before the
dedicated list/filter page and reference-management UI are built.

## Migrations

A single migration in `pay/migrations/` creates all five tables (`Status`,
`Type`, `Category`, `Subcategory`, `CashFlowRecord`) with their FKs and
constraints as described above.

## Testing

Manual verification once the environment has Django installed:
- `python manage.py makemigrations pay && python manage.py migrate` runs
  cleanly.
- In `/admin/`, create a Type, a Category under it, a Subcategory under that
  Category, a Status, then a CashFlowRecord referencing them — saves
  successfully.
- Attempting to delete a Category that has a Subcategory (or is referenced
  by a record) is blocked with a protected-error page.
- Creating a `CashFlowRecord` with a `subcategory` that doesn't belong to
  the selected `category` fails validation (via `full_clean()` /
  admin form save).