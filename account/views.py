from django.urls import reverse_lazy
from django.views.generic import CreateView

from common.views import BaseView

from .forms import RegisterForm


class RegisterView(BaseView, CreateView):
    form_class = RegisterForm
    template_name = 'account/register.html'
    success_url = reverse_lazy('admin:login')