from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('customer', 'مشتری'),
        ('support', 'پشتیبان'),
        ('admin', 'مدیر'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField(max_length=15, blank=True)
    avatar = models.URLField(blank=True)

    @property
    def can_manage_categories(self) -> bool:
        return self.is_superuser or self.role == 'admin'

    @property
    def can_view_categories(self) -> bool:
        # همه نقش‌ها می‌توانند دسته‌بندی‌ها را برای ثبت/فیلتر تیکت ببینند،
        # ولی تغییر دسته‌بندی‌ها فقط با can_manage_categories مجاز است.
        return True

    @property
    def can_manage_tickets(self) -> bool:
        return self.is_superuser or self.role in ('admin', 'support')
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
