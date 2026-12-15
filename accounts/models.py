from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class CoupleProfile(models.Model):
    user = models.OneToOneField(User, related_name="profile", on_delete=models.CASCADE)
    display_name = models.CharField(max_length=120, default="Our Couple")
    is_staff_role = models.BooleanField(default=False)
    district = models.CharField(max_length=60, blank=True)
    marriage_stage = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.display_name})"


@receiver(post_save, sender=User)
def ensure_profile(sender, instance, created, **kwargs):
    if created:
        CoupleProfile.objects.create(user=instance, display_name=instance.username)