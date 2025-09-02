from django.contrib import admin
from .models import Newslatter, TrySend, Message, Recipient


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', )
    list_filter = ('email', )
    search_fields = ('email',)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('topic', 'body')
    list_filter = ('topic',)
    search_fields = ('body', 'topic')


@admin.register(Newslatter)
class NewslatterAdmin(admin.ModelAdmin):
    list_display = ('status',)
    list_filter = ('status',)


@admin.register(TrySend)
class TrySendAdmin(admin.ModelAdmin):
    list_display = ('answer_server', 'status')
