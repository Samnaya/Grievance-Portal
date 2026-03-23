from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class CustomUser(AbstractUser):
    """
    Custom user model to handle Citizens, Department Officials, and Admins.
    """
    class Role(models.TextChoices):
        CITIZEN = 'CITIZEN', _('Citizen')
        OFFICIAL = 'OFFICIAL', _('Department Official')
        ADMIN = 'ADMIN', _('System Admin')

    role = models.CharField(_('Role'), max_length=15, choices=Role.choices, default=Role.CITIZEN)
    phone_number = models.CharField(_('Phone Number'), max_length=15, blank=True, null=True)
    
    # If the user is an official, link them to a specific department
    department = models.ForeignKey(
        'grievances.Department', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='officials',
        help_text=_("Only applicable for Department Officials")
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"