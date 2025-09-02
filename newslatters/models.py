from django.db import models
from users.models import User


class Recipient(models.Model):
    email = models.EmailField(unique=True, blank=True, null=True, verbose_name="Почта")
    name = models.CharField(max_length=50, blank=True, null=True, verbose_name="Ф.И.О.")
    comment = models.TextField(max_length=200, blank=True, null=True, verbose_name="Комментарий")
    owner = models.ForeignKey(User, max_length=50, on_delete=models.CASCADE, blank=True, null=True, verbose_name="Владелец рассылки")

    class Meta:
        verbose_name = "Получатель рассылки"
        verbose_name_plural = "Получатели рассылки"

    def __str__(self):
        return self.name


class Message(models.Model):
    topic = models.CharField(max_length=100, blank=True, null=True, verbose_name="Тема")
    body = models.TextField(blank=True, null=True, verbose_name="Тело письма")
    owner = models.ForeignKey(User, max_length=50, on_delete=models.CASCADE, blank=True, null=True,
                              verbose_name="Владелец рассылки")

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"

    def __str__(self):
        return self.topic


class Newslatter(models.Model):
    CREATED = "CR"
    LAUNCH = "LH"
    COMPLETED = "COMP"

    STATUS_CHOICES = [
        (CREATED, "Создана"),
        (LAUNCH, "Запущена"),
        (COMPLETED, "Завершена")
    ]

    created_ad = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    end_send = models.DateTimeField(auto_now=True, verbose_name="Дата окончания отправки")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=CREATED, blank=True, null=True,
                              verbose_name="Статус")
    message = models.ForeignKey(Message, on_delete=models.CASCADE, blank=True, null=True, related_name="messages",
                                verbose_name="Сообщение")
    recipients = models.ManyToManyField(Recipient)
    owner = models.ForeignKey(User, max_length=50, on_delete=models.CASCADE, blank=True, null=True,
                              verbose_name="Владелец рассылки")

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"

    def __str__(self):
        return self.status


class TrySend(models.Model):
    SUCCESS = "SS"
    NOT_SUCCESS = "NOT_SS"

    STATUS_CHOICES = [
        (SUCCESS, "Успешно"),
        (NOT_SUCCESS, "Не успешно")
    ]

    date_try = models.DateTimeField(auto_now_add=True, verbose_name="Дата попытки рассылки")
    answer_server = models.TextField(max_length=500, blank=True, null=True, verbose_name="Ответ почтового сервера")
    newslatter = models.ForeignKey(Newslatter, on_delete=models.CASCADE, related_name="newslatters", blank=True,
                                   null=True, verbose_name="Рассылка")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, blank=True, null=True, verbose_name="Статус")

    class Meta:
        verbose_name = "Попытка рассылки"
        verbose_name_plural = "Попытки рассылки"

    def __str__(self):
        return self.status


