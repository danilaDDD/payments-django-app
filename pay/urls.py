from django.urls import path

from .views import (
    CategoryOptionsView,
    IndexView,
    RecordCreateView,
    RecordDeleteView,
    RecordUpdateView,
    SubcategoryOptionsView,
)

app_name = 'pay'

urlpatterns = [
    path('', IndexView.as_view(), name='home'),
    path('records/create/', RecordCreateView.as_view(), name='record-create'),
    path('records/<int:pk>/edit/', RecordUpdateView.as_view(), name='record-update'),
    path('records/<int:pk>/delete/', RecordDeleteView.as_view(), name='record-delete'),
    path('records/categories/', CategoryOptionsView.as_view(), name='category-options'),
    path('records/subcategories/', SubcategoryOptionsView.as_view(), name='subcategory-options'),
]