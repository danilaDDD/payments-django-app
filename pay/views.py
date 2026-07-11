from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import ProtectedError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView

from common.views import BaseView

from .forms import CashFlowRecordForm, CategoryForm, RecordFilterForm, StatusForm, SubcategoryForm, TypeForm
from .models import CashFlowRecord, Category, Status, Subcategory, Type


class IndexView(LoginRequiredMixin, BaseView, ListView):
    template_name = 'pay/home.html'
    context_object_name = 'records'
    queryset = CashFlowRecord.objects.select_related('status', 'type', 'category', 'subcategory')

    def get_queryset(self):
        queryset = super().get_queryset()
        form = RecordFilterForm(self.request.GET)
        if form.is_valid():
            data = form.cleaned_data
            if data['date_from']:
                queryset = queryset.filter(date__gte=data['date_from'])
            if data['date_to']:
                queryset = queryset.filter(date__lte=data['date_to'])
            if data['status']:
                queryset = queryset.filter(status=data['status'])
            if data['type']:
                queryset = queryset.filter(type=data['type'])
            if data['category']:
                queryset = queryset.filter(category=data['category'])
            if data['subcategory']:
                queryset = queryset.filter(subcategory=data['subcategory'])
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = RecordFilterForm(self.request.GET)
        return context


class CategoryOptionsView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        type_id = request.GET.get('type')
        categories = Category.objects.filter(type_id=type_id).order_by('name') if type_id else Category.objects.none()
        return JsonResponse({'results': [{'id': c.pk, 'name': c.name} for c in categories]})


class SubcategoryOptionsView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        category_id = request.GET.get('category')
        subcategories = (
            Subcategory.objects.filter(category_id=category_id).order_by('name')
            if category_id else Subcategory.objects.none()
        )
        return JsonResponse({'results': [{'id': s.pk, 'name': s.name} for s in subcategories]})


class RecordFormMixin(LoginRequiredMixin, BaseView):
    form_class = CashFlowRecordForm
    template_name = 'pay/record_form.html'
    success_url = reverse_lazy('pay:home')


class RecordCreateView(RecordFormMixin, CreateView):
    model = CashFlowRecord


class RecordUpdateView(RecordFormMixin, UpdateView):
    model = CashFlowRecord


class RecordDeleteView(LoginRequiredMixin, DeleteView):
    model = CashFlowRecord
    success_url = reverse_lazy('pay:home')
    http_method_names = ['post']


DICTIONARY_TABS = {
    'statuses': {
        'model': Status,
        'form_class': StatusForm,
        'tab_label': 'Статусы',
        'verbose_name': 'Статус',
        'queryset': lambda: Status.objects.order_by('name'),
        'columns': [],
        'create_url_name': 'pay:status-create',
        'update_url_name': 'pay:status-update',
        'delete_url_name': 'pay:status-delete',
    },
    'types': {
        'model': Type,
        'form_class': TypeForm,
        'tab_label': 'Типы',
        'verbose_name': 'Тип',
        'queryset': lambda: Type.objects.order_by('name'),
        'columns': [],
        'create_url_name': 'pay:type-create',
        'update_url_name': 'pay:type-update',
        'delete_url_name': 'pay:type-delete',
    },
    'categories': {
        'model': Category,
        'form_class': CategoryForm,
        'tab_label': 'Категории',
        'verbose_name': 'Категория',
        'queryset': lambda: Category.objects.select_related('type').order_by('type__name', 'name'),
        'columns': ['type'],
        'create_url_name': 'pay:category-create',
        'update_url_name': 'pay:category-update',
        'delete_url_name': 'pay:category-delete',
    },
    'subcategories': {
        'model': Subcategory,
        'form_class': SubcategoryForm,
        'tab_label': 'Подкатегории',
        'verbose_name': 'Подкатегория',
        'queryset': lambda: Subcategory.objects.select_related('category__type').order_by(
            'category__type__name', 'category__name', 'name',
        ),
        'columns': ['category'],
        'create_url_name': 'pay:subcategory-create',
        'update_url_name': 'pay:subcategory-update',
        'delete_url_name': 'pay:subcategory-delete',
    },
}


class DictionaryView(LoginRequiredMixin, BaseView, TemplateView):
    template_name = 'pay/dictionaries.html'
    tab = None

    def get_active_tab(self):
        tab = self.tab or self.request.GET.get('tab')
        return tab if tab in DICTIONARY_TABS else 'statuses'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        tab = self.get_active_tab()
        config = DICTIONARY_TABS[tab]

        form = kwargs.get('form')
        if form is None:
            edit_id = self.request.GET.get('edit')
            instance = config['model'].objects.filter(pk=edit_id).first() if edit_id else None
            form = config['form_class'](instance=instance)

        context.update({
            'tabs': DICTIONARY_TABS,
            'active_tab': tab,
            'items': config['queryset'](),
            'form': form,
            'verbose_name': config['verbose_name'],
            'columns': config['columns'],
            'editing': form.instance.pk is not None,
            'create_url_name': config['create_url_name'],
            'update_url_name': config['update_url_name'],
            'delete_url_name': config['delete_url_name'],
        })
        return context


def render_dictionary_page(request, tab, form):
    view = DictionaryView()
    view.setup(request)
    view.tab = tab
    context = view.get_context_data(form=form)
    return render(request, view.template_name, context)


class DictionarySaveView(LoginRequiredMixin, View):
    tab = None
    http_method_names = ['post']

    def post(self, request, *args, **kwargs):
        config = DICTIONARY_TABS[self.tab]
        instance = get_object_or_404(config['model'], pk=kwargs['pk']) if 'pk' in kwargs else None
        form = config['form_class'](request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return redirect(f"{reverse('pay:dictionaries')}?tab={self.tab}")
        return render_dictionary_page(request, self.tab, form)


class DictionaryDeleteView(LoginRequiredMixin, View):
    tab = None
    http_method_names = ['post']

    def post(self, request, *args, **kwargs):
        config = DICTIONARY_TABS[self.tab]
        instance = get_object_or_404(config['model'], pk=kwargs['pk'])
        try:
            instance.delete()
        except ProtectedError:
            messages.error(request, 'Нельзя удалить: используется в записях или подкатегориях.')
        return redirect(f"{reverse('pay:dictionaries')}?tab={self.tab}")


class StatusSaveView(DictionarySaveView):
    tab = 'statuses'


class StatusDeleteView(DictionaryDeleteView):
    tab = 'statuses'


class TypeSaveView(DictionarySaveView):
    tab = 'types'


class TypeDeleteView(DictionaryDeleteView):
    tab = 'types'


class CategorySaveView(DictionarySaveView):
    tab = 'categories'


class CategoryDeleteView(DictionaryDeleteView):
    tab = 'categories'


class SubcategorySaveView(DictionarySaveView):
    tab = 'subcategories'


class SubcategoryDeleteView(DictionaryDeleteView):
    tab = 'subcategories'