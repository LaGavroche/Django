"""
Signaux Django pour l'application library.
"""
from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
from django.conf import settings

from .models import Loan, Book


@receiver(pre_save, sender=Loan)
def validate_loan_before_save(sender, instance, **kwargs):
    """
    Validation avant sauvegarde d'un emprunt.
    - Vérifie la disponibilité du livre
    - Vérifie la limite d'emprunts par utilisateur
    - Calcule la date de retour prévue
    """
    # Ne valider que les nouveaux emprunts
    if instance.pk is None:
        # Vérifier la disponibilité du livre
        if not instance.book.is_available():
            raise ValidationError(
                f"Le livre '{instance.book.title}' n'est pas disponible."
            )

        # Vérifier la limite d'emprunts par utilisateur
        if not Loan.user_can_borrow(instance.library_card_number):
            max_loans = getattr(settings, 'MAX_LOANS_PER_USER', 5)
            raise ValidationError(
                f"L'utilisateur a atteint la limite de {max_loans} emprunts actifs."
            )

        # Calculer la date de retour prévue si non définie
        if not instance.due_date:
            loan_duration = getattr(settings, 'LOAN_DURATION_DAYS', 14)
            instance.due_date = timezone.now() + timedelta(days=loan_duration)


@receiver(post_save, sender=Loan)
def update_book_availability_on_save(sender, instance, created, **kwargs):
    """
    Met à jour la disponibilité du livre après sauvegarde d'un emprunt.
    - Décrémente à la création
    - Incrémente au retour
    """
    if created:
        # Nouvel emprunt : décrémenter les copies disponibles
        instance.book.decrement_copies()
    else:
        # Mise à jour : vérifier si l'emprunt est retourné
        if instance.status == Loan.Status.RETURNED and instance.return_date:
            # Vérifier qu'on n'a pas déjà incrémenté
            # En utilisant une variable pour éviter les doubles incrémentations
            if not getattr(instance, '_copies_incremented', False):
                instance.book.increment_copies()
                instance._copies_incremented = True


@receiver(post_delete, sender=Loan)
def update_book_availability_on_delete(sender, instance, **kwargs):
    """
    Libère un exemplaire si l'emprunt supprimé était actif.
    """
    if instance.status == Loan.Status.ACTIVE:
        instance.book.increment_copies()


def update_overdue_loans():
    """
    Met à jour le statut des emprunts en retard.
    Cette fonction devrait être appelée périodiquement (cron, celery, etc.)
    """
    now = timezone.now()
    overdue_loans = Loan.objects.filter(
        status=Loan.Status.ACTIVE,
        due_date__lt=now
    )
    overdue_loans.update(status=Loan.Status.OVERDUE)
    return overdue_loans.count()
