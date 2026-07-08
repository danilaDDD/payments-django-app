from django.contrib.auth.views import LoginView as BaseLoginView
from django.contrib.auth.views import LogoutView as BaseLogoutView
from django.urls import reverse_lazy
from django.views.generic import CreateView

from common.views import BaseView

from .forms import LoginForm, RegisterForm


class RegisterView(BaseView, CreateView):
    form_class = RegisterForm
    template_name = 'account/register.html'
    success_url = reverse_lazy('account:login')


class LoginView(BaseView, BaseLoginView):
    form_class = LoginForm
    template_name = 'account/login.html'
    redirect_authenticated_user = True


class LogoutView(BaseLogoutView):
    next_page = 'account:login'