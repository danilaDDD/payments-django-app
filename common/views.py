from django.urls import reverse
from django.views.generic.base import ContextMixin


class BaseView(ContextMixin):
    site_name = 'ДДС'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['site_name'] = self.site_name

        context['sidebar_items'] = self.get_sidebar_items()
        return context

    def get_sidebar_items(self):
        if self.request.user.is_authenticated:
            return [
                {'label': 'Главная', 'url': reverse('pay:home')},
                {'label': 'Справочники', 'url': reverse('pay:dictionaries')},
                {'label': 'Добавить запись', 'url': reverse('pay:record-create')},
            ]
        return [
            {'label': 'Вход', 'url': reverse('account:login')},
            {'label': 'Регистрация', 'url': reverse('account:register')},
        ]
