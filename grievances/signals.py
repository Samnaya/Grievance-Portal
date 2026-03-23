from django.db.models.signals import pre_save
from django.dispatch import receiver
from .models import Complaint

@receiver(pre_save, sender=Complaint)
def auto_route_complaint(sender, instance, **kwargs):
    """
    Automatically routes the complaint to the correct department before saving to the database.
    This fulfills the "automatically passed on to respective departments" requirement.
    """
    if instance.category and not instance.assigned_department:
        # Assign the department linked to the chosen category
        instance.assigned_department = instance.category.department
        
        # Update status to indicate it has been routed
        if instance.status == 'PENDING':
            instance.status = 'ROUTED'