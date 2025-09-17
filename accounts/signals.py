from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from .models import User

@receiver(post_save, sender=User)
def send_activation_code(sender, instance, created, **kwargs):
    if created:
        send_mail(
            subject="Activate your account",
            message=f"Your activation code: {instance.activation_code}",
            from_email="no-reply@newsapi.local",
            recipient_list=[instance.email],
        )
