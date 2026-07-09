from django import forms

from .models import CashFlowRecord, Category, Subcategory


class CashFlowRecordForm(forms.ModelForm):
    class Meta:
        model = CashFlowRecord
        fields = ['date', 'status', 'type', 'category', 'subcategory', 'amount', 'comment']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'comment': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.select_related('type')
        self.fields['category'].label_from_instance = lambda obj: f'{obj.name} ({obj.type.name})'
        self.fields['subcategory'].queryset = Subcategory.objects.select_related('category')
        self.fields['subcategory'].label_from_instance = lambda obj: f'{obj.name} ({obj.category.name})'
        self.fields['date'].label = 'Дата'
        self.fields['status'].label = 'Статус'
        self.fields['type'].label = 'Тип'
        self.fields['category'].label = 'Категория'
        self.fields['subcategory'].label = 'Подкатегория'
        self.fields['amount'].label = 'Сумма'
        self.fields['comment'].label = 'Комментарий'
        for name, field in self.fields.items():
            css = 'form-select' if name in ('status', 'type', 'category', 'subcategory') else 'form-control'
            field.widget.attrs.update({'class': css})