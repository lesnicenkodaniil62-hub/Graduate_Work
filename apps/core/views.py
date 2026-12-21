# ============================================
# Представления (views) приложения core
# ============================================
# Views for the core application
# ============================================
from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib import messages
from .forms import FeedbackForm


# ============================================
# Главная страница с формой обратной связи
# ============================================
# Home page with feedback form
# ============================================
class IndexView(TemplateView):
    """
    Главная страница ресторана с формой обратной связи.
    Restaurant home page with feedback form.
    """
    template_name = 'core/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['feedback_form'] = FeedbackForm()
        return context

    def post(self, request, *args, **kwargs):
        """
        Обработка POST-запроса для отправки формы обратной связи.
        Handling POST request for feedback form submission.
        """
        form = FeedbackForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Спасибо за ваше сообщение! Мы свяжемся с вами в ближайшее время.'
            )
            return self.render_to_response(self.get_context_data())
        else:
            messages.error(
                request,
                'Пожалуйста, исправьте ошибки в форме.'
            )
            return self.render_to_response(self.get_context_data(feedback_form=form))


# ============================================
# Страница "О ресторане"
# ============================================
# "About" page
# ============================================
class AboutView(TemplateView):
    """
    Страница с информацией о ресторане.
    Page with information about the restaurant.
    """
    template_name = 'core/about.html'