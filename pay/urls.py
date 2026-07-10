from django.urls import path

from .views import (
    CategoryDeleteView,
    CategoryOptionsView,
    CategorySaveView,
    DictionaryView,
    IndexView,
    RecordCreateView,
    RecordDeleteView,
    RecordUpdateView,
    StatusDeleteView,
    StatusSaveView,
    SubcategoryDeleteView,
    SubcategoryOptionsView,
    SubcategorySaveView,
    TypeDeleteView,
    TypeSaveView,
)

app_name = 'pay'

urlpatterns = [
    path('', IndexView.as_view(), name='home'),
    path('records/create/', RecordCreateView.as_view(), name='record-create'),
    path('records/<int:pk>/edit/', RecordUpdateView.as_view(), name='record-update'),
    path('records/<int:pk>/delete/', RecordDeleteView.as_view(), name='record-delete'),
    path('records/categories/', CategoryOptionsView.as_view(), name='category-options'),
    path('records/subcategories/', SubcategoryOptionsView.as_view(), name='subcategory-options'),
    path('dictionaries/', DictionaryView.as_view(), name='dictionaries'),
    path('dictionaries/statuses/create/', StatusSaveView.as_view(), name='status-create'),
    path('dictionaries/statuses/<int:pk>/edit/', StatusSaveView.as_view(), name='status-update'),
    path('dictionaries/statuses/<int:pk>/delete/', StatusDeleteView.as_view(), name='status-delete'),
    path('dictionaries/types/create/', TypeSaveView.as_view(), name='type-create'),
    path('dictionaries/types/<int:pk>/edit/', TypeSaveView.as_view(), name='type-update'),
    path('dictionaries/types/<int:pk>/delete/', TypeDeleteView.as_view(), name='type-delete'),
    path('dictionaries/categories/create/', CategorySaveView.as_view(), name='category-create'),
    path('dictionaries/categories/<int:pk>/edit/', CategorySaveView.as_view(), name='category-update'),
    path('dictionaries/categories/<int:pk>/delete/', CategoryDeleteView.as_view(), name='category-delete'),
    path('dictionaries/subcategories/create/', SubcategorySaveView.as_view(), name='subcategory-create'),
    path('dictionaries/subcategories/<int:pk>/edit/', SubcategorySaveView.as_view(), name='subcategory-update'),
    path('dictionaries/subcategories/<int:pk>/delete/', SubcategoryDeleteView.as_view(), name='subcategory-delete'),
]