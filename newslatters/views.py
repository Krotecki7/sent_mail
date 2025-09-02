from django.core.exceptions import PermissionDenied
from django.core.mail import send_mail
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from config import settings
from .forms import NewslatterForm, NewslatterUForm, MessageForm, RecipientForm, NewslatterManagerForm
from .models import Recipient, Message, Newslatter, TrySend
from .services import send_message
from django.core.cache import cache


def home(request):
    context = cache.get('home')

    if not context:
        total_newsletters = Newslatter.objects.count()
        active_newsletters = Newslatter.objects.filter(status='Запущена').count()

        unique_recipients = Recipient.objects.values('email').distinct().count()

        context = {
            'total_newsletters': total_newsletters,
            'active_newsletters': active_newsletters,
            'unique_recipients': unique_recipients,
        }
        cache.set('home', context, 60 * 15)

    return render(request, 'newslatters/home.html', context)


class RecipientListView(ListView):
    model = Recipient
    template_name = 'newslatters/recipient/recipient_list.html'


class RecipientDetailView(DetailView):
    model = Recipient
    template_name = 'newslatters/recipient/recipient_detail.html'


class RecipientCreateView(CreateView):
    model = Recipient
    form_class = RecipientForm
    template_name = 'newslatters/recipient/recipient_form.html'
    success_url = reverse_lazy('newslatters:recipient_list')

    def form_valid(self, form):
        recipient = form.save()
        user = self.request.user
        recipient.owner = user
        recipient.save()
        return super().form_valid(form)


class RecipientUpdateView(UpdateView):
    model = Recipient
    form_class = RecipientForm
    template_name = 'newslatters/recipient/recipient_form.html'
    success_url = reverse_lazy('newslatters:recipient_list')

    def get_success_url(self):
        return reverse('newslatters:recipient_detail', args=[self.kwargs.get('pk')])


class RecipientDeleteView(DeleteView):
    model = Recipient
    template_name = 'newslatters/recipient/recipient_confirm_delete.html'
    success_url = reverse_lazy('newslatters:recipient_list')


class MessageListView(ListView):
    model = Message
    template_name = 'newslatters/message/message_list.html'


class MessageDetailView(DetailView):
    model = Message
    template_name = 'newslatters/message/message_detail.html'


class MessageCreateView(CreateView):
    model = Message
    template_name = 'newslatters/message/message_form.html'
    form_class = MessageForm
    success_url = reverse_lazy('newslatters:message_list')

    def form_valid(self, form):
        message = form.save()
        user = self.request.user
        message.owner = user
        message.save()
        return super().form_valid(form)


class MessageUpdateView(UpdateView):
    model = Message
    template_name = 'newslatters/message/message_form.html'
    form_class = MessageForm
    success_url = reverse_lazy('newslatters:message_list')

    def get_success_url(self):
        return reverse('newslatters:message_detail', args=[self.kwargs.get('pk')])


class MessageDeleteView(DeleteView):
    model = Message
    template_name = 'newslatters/message/message_confirm_delete.html'
    success_url = reverse_lazy('newslatters:message_list')


class NewslatterListView(ListView):
    model = Newslatter
    template_name = 'newslatters/newsletter/newsletter_list.html'


class NewslatterDetailView(DetailView):
    model = Newslatter
    template_name = 'newslatters/newsletter/newsletter_detail.html'

    def get_queryset(self):
        if self.request.user.groups.filter(name='Manager').exists():
            queryset = cache.get('newslatter_list_for_manager')
            if not queryset:
                queryset = super().get_queryset()
                cache.set('newslatter_list_for_manager', queryset, 60 * 15)
            return queryset
        return super().get_queryset()


class NewslatterCreateView(CreateView):
    model = Newslatter
    form_class = NewslatterUForm
    template_name = 'newslatters/newsletter/newsletter_form.html'
    success_url = reverse_lazy('newslatters:newsletter_list')

    def form_valid(self, form):
        newsletter = form.save()
        user = self.request.user
        newsletter.owner = user
        newsletter.save()
        return super().form_valid(form)


class NewslatterUpdateView(UpdateView):
    model = Newslatter
    form_class = NewslatterUForm
    template_name = 'newslatters/newsletter/newsletter_form.html'
    success_url = reverse_lazy('newslatters:newsletter_list')

    def get_success_url(self):
        return reverse('newslatters:newsletter_detail', args=[self.kwargs.get('pk')])

    def get_form_class(self):
        user = self.request.user
        if user == self.object.owner:
            return NewsletterUForm
        elif user.groups.filter(name='Manager').exists():
            return NewslatterManagerForm
        raise PermissionDenied


class NewslatterDeleteView(DeleteView):
    model = Newslatter
    template_name = 'newslatters/newsletter/newsletter_confirm_delete.html'
    success_url = reverse_lazy('newslatters:newsletter_list')


class TrySendListView(ListView):
    model = TrySend
    template_name = 'newsletters/newsletter_attempt_list.html'
    context_object_name = 'attempts'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        attempts = self.get_queryset()
        context['total_attempts'] = attempts.count()
        context['successful_attempts'] = attempts.filter(status='Успешно').count()
        context['unsucessful_attempts'] = attempts.filter(status='Не успешно').count()
        context['sending_mails'] = sum(
            attempt.newsletter.recipient.count()
            for attempt in attempts.filter(status='Успешно')
        )
        return context

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            raise PermissionDenied("Вы не авторизованы")

        cache_key = f'newsletter_attempts_user_{self.request.user.pk}'
        queryset = cache.get(cache_key)
        if not queryset:
            queryset = NewsletterAttempt.objects.filter(newsletter__owner=self.request.user).order_by('-date_attempt')
            cache.set(cache_key, queryset, 60 * 15)

        return queryset


class TrySendDetailView(DetailView):
    model = TrySend
    template_name = 'newslatters/newsletter_attempt_detail.html'


class SendNewsletterView(View):
    template_name = 'newslatters/send_newsletter.html'

    def get(self, request, pk):
        newsletter = get_object_or_404(Newslatter, pk=pk, owner=request.user)

        success = send_message(newsletter.pk, request)

        if success:
            print('Рассылка успешно отправлена')
        else:
            print('Рассылка не отправлена')

        return redirect('newslatters:newsletter_list')
