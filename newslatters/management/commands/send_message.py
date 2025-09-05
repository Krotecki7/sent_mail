from django.core.management import BaseCommand
from django.utils import timezone
from newslatters.models import Newslatter
from newslatters.services import send_message


class Command(BaseCommand):
    help = 'Send current newsletters'

    def handle(self, *args, **options):
        now = timezone.now()
        try:
            newsletters = Newslatter.objects.filter(
                created_ad__lte=now,
                end_send__gte=now,
                status__in=[Newslatter.CREATED, Newslatter.LAUNCH]
            )
            for newsletter in newsletters:
                send_message(newsletter.pk)

                if newsletter.status == Newsletter.CREATED:
                    newsletter.status = Newsletter.LAUNCH
                    newsletter.save()
            return 'Рассылки отправлены.'
        except Exception as ex:
            return str(ex)
