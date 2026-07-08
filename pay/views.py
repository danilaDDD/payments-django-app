from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from common.views import BaseView


class IndexView(LoginRequiredMixin, BaseView, TemplateView):
    template_name = 'pay/home.html'