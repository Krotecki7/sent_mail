from django.utils import timezone
from django.utils.timezone import localtime
from django.core.mail import send_mail
from .models import Newslatter, TrySend
from config.settings import EMAIL_HOST_USER


def send_message(pk, request=None):
    """Отправка рассылки по требованию"""
    newsletter = Newslatter.objects.get(pk=pk)
    now = timezone.now()

    if request and newsletter.owner != request.user:
        TrySend.objects.create(
            newslatter=newsletter,
            status=TrySend.NOT_SUCCESS,
            answer_server=f'Рассылку пытался отправить посторонний человек: {request.user.email}',
            date_try=now,
        )
        return False

    subject = newsletter.message.topic
    message = newsletter.message.body
    recipient_list = [recipient.email for recipient in newsletter.recipients.all()]

    if newsletter.status == Newslatter.COMPLETED:
        TrySend.objects.create(
            newslatter=newsletter,
            status=TrySend.NOT_SUCCESS,
            answer_server='Рассылка уже завершена',
            date_try=now,
        )
        return False

    if now < newsletter.created_ad:
        TrySend.objects.create(
            newslatter=newsletter,
            status=TrySend.NOT_SUCCESS,
            answer_server=f'Время рассылки еще не наступило (начало - {newsletter.created_ad}, сейчас - {now})',
            date_try=now,
        )
        return False
    elif now > newsletter.end_send:
        newsletter.status = Newslatter.COMPLETED
        newsletter.save()
        TrySend.objects.create(
            newslatter=newsletter,
            status=TrySend.NOT_SUCCESS,
            answer_server=f'Время рассылки уже прошло (конец - {newsletter.end_send}, сейчас - {now})',
            date_try=now,
        )
        return False

    if not recipient_list:
        TrySend.objects.create(
            newslatter=newsletter,
            status=TrySend.NOT_SUCCESS,
            answer_server='Нет получателей рассылки',
            date_try=now,
        )
        return False

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=EMAIL_HOST_USER,
            recipient_list=recipient_list,
            fail_silently=False,
        )

        TrySend.objects.create(
            newslatter=newsletter,
            status=TrySend.SUCCESS,
            answer_server='Рассылка отправлена',
            date_try=now,
        )
        if newsletter.status == Newslatter.CREATED:
            newsletter.status = Newslatter.LAUNCH
            newsletter.save()

        return True

    except Exception as ex:
        TrySend.objects.create(
            newslatter=newsletter,
            status=TrySend.NOT_SUCCESS,
            answer_server=str(ex),
            date_try=now,
        )
        return False
