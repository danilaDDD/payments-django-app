from django import forms

from .models import CashFlowRecord, Category, Status, Subcategory, Type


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


class RecordFilterForm(forms.Form):
    date_from = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}), label='Дата с')
    date_to = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}), label='Дата по')
    status = forms.ModelChoiceField(required=False, queryset=Status.objects.order_by('name'), label='Статус')
    type = forms.ModelChoiceField(required=False, queryset=Type.objects.order_by('name'), label='Тип')
    category = forms.ModelChoiceField(required=False, queryset=Category.objects.select_related('type'), label='Категория')
    subcategory = forms.ModelChoiceField(
        required=False, queryset=Subcategory.objects.select_related('category'), label='Подкатегория',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].label_from_instance = lambda obj: f'{obj.name} ({obj.type.name})'
        self.fields['subcategory'].label_from_instance = lambda obj: f'{obj.name} ({obj.category.name})'
        for field in self.fields.values():
            css = 'form-select' if isinstance(field, forms.ModelChoiceField) else 'form-control'
            field.widget.attrs.update({'class': css})


class StatusForm(forms.ModelForm):
    class Meta:
        model = Status
        fields = ['name']
        labels = {'name': 'Название'}
        widgets = {'name': forms.TextInput(attrs={'class': 'form-control'})}


class TypeForm(forms.ModelForm):
    class Meta:
        model = Type
        fields = ['name']
        labels = {'name': 'Название'}
        widgets = {'name': forms.TextInput(attrs={'class': 'form-control'})}


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['type', 'name']
        labels = {'type': 'Тип', 'name': 'Название'}
        widgets = {'name': forms.TextInput(attrs={'class': 'form-control'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['type'].queryset = Type.objects.order_by('name')
        self.fields['type'].widget.attrs.update({'class': 'form-select'})


class SubcategoryForm(forms.ModelForm):
    class Meta:
        model = Subcategory
        fields = ['category', 'name']
        labels = {'category': 'Категория', 'name': 'Название'}
        widgets = {'name': forms.TextInput(attrs={'class': 'form-control'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.select_related('type').order_by('type__name', 'name')
        self.fields['category'].label_from_instance = lambda obj: f'{obj.name} ({obj.type.name})'
        self.fields['category'].widget.attrs.update({'class': 'form-select'})