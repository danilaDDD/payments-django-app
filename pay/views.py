from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from common.views import BaseView

from .forms import CashFlowRecordForm
from .models import CashFlowRecord, Category, Subcategory


class IndexView(LoginRequiredMixin, BaseView, ListView):
    template_name = 'pay/home.html'
    context_object_name = 'records'
    queryset = CashFlowRecord.objects.select_related('status', 'type', 'category', 'subcategory')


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