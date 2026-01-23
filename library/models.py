"""
Modèles de données pour l'application de gestion de bibliothèque.
"""
from datetime import timedelta
from django.db import models
from django.utils import timezone
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse

from .validators import validate_isbn13, validate_publication_year, validate_library_card


class Category(models.Model):
    """Catégorie de livres."""

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Nom'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    image = models.ImageField(
        upload_to='categories/',
        blank=True,
        null=True,
        verbose_name='Image'
    )

    class Meta:
        verbose_name = 'Catégorie'
        verbose_name_plural = 'Catégories'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('library:books_by_category', kwargs={'pk': self.pk})

    @property
    def book_count(self):
        """Retourne le nombre de livres dans cette catégorie."""
        return self.books.count()


class Author(models.Model):
    """Auteur de livres."""

    first_name = models.CharField(
        max_length=100,
        verbose_name='Prénom'
    )
    last_name = models.CharField(
        max_length=100,
        verbose_name='Nom'
    )
    birth_date = models.DateField(
        blank=True,
        null=True,
        verbose_name='Date de naissance'
    )
    death_date = models.DateField(
        blank=True,
        null=True,
        verbose_name='Date de décès'
    )
    nationality = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Nationalité'
    )
    biography = models.TextField(
        blank=True,
        verbose_name='Biographie'
    )
    website = models.URLField(
        blank=True,
        verbose_name='Site web'
    )
    photo = models.ImageField(
        upload_to='authors/',
        blank=True,
        null=True,
        verbose_name='Photo'
    )

    class Meta:
        verbose_name = 'Auteur'
        verbose_name_plural = 'Auteurs'
        ordering = ['last_name', 'first_name']
        unique_together = ['first_name', 'last_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def get_absolute_url(self):
        return reverse('library:author_detail', kwargs={'pk': self.pk})

    @property
    def full_name(self):
        """Retourne le nom complet de l'auteur."""
        return f"{self.first_name} {self.last_name}"

    @property
    def book_count(self):
        """Retourne le nombre de livres de cet auteur."""
        return self.books.count()

    @property
    def is_alive(self):
        """Indique si l'auteur est encore vivant."""
        return self.death_date is None


class Book(models.Model):
    """Livre de la bibliothèque."""

    LANGUAGE_CHOICES = [
        ('fr', 'Français'),
        ('en', 'Anglais'),
        ('es', 'Espagnol'),
        ('de', 'Allemand'),
        ('it', 'Italien'),
        ('pt', 'Portugais'),
        ('other', 'Autre'),
    ]

    title = models.CharField(
        max_length=255,
        verbose_name='Titre'
    )
    isbn = models.CharField(
        max_length=17,
        unique=True,
        validators=[validate_isbn13],
        verbose_name='ISBN-13',
        help_text='Format: 978-X-XXXX-XXXX-X'
    )
    publication_year = models.IntegerField(
        validators=[validate_publication_year],
        verbose_name='Année de publication'
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name='books',
        verbose_name='Auteur'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='books',
        verbose_name='Catégorie'
    )
    available_copies = models.PositiveIntegerField(
        default=1,
        verbose_name='Exemplaires disponibles'
    )
    total_copies = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name='Nombre total d\'exemplaires'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    language = models.CharField(
        max_length=10,
        choices=LANGUAGE_CHOICES,
        default='fr',
        verbose_name='Langue'
    )
    pages = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name='Nombre de pages'
    )
    publisher = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Éditeur'
    )
    cover_image = models.ImageField(
        upload_to='covers/',
        blank=True,
        null=True,
        verbose_name='Image de couverture'
    )
    added_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date d\'ajout'
    )

    class Meta:
        verbose_name = 'Livre'
        verbose_name_plural = 'Livres'
        ordering = ['title']

    def __str__(self):
        return f"{self.title} - {self.author}"

    def get_absolute_url(self):
        return reverse('library:book_detail', kwargs={'pk': self.pk})

    def is_available(self):
        """Vérifie si au moins un exemplaire est disponible."""
        return self.available_copies > 0

    def decrement_copies(self):
        """Décrémente le nombre d'exemplaires disponibles."""
        if self.available_copies > 0:
            self.available_copies -= 1
            self.save(update_fields=['available_copies'])
            return True
        return False

    def increment_copies(self):
        """Incrémente le nombre d'exemplaires disponibles."""
        if self.available_copies < self.total_copies:
            self.available_copies += 1
            self.save(update_fields=['available_copies'])
            return True
        return False

    def get_active_loans(self):
        """Retourne les emprunts actifs pour ce livre."""
        return self.loans.filter(status=Loan.Status.ACTIVE)

    @property
    def occupation_rate(self):
        """Retourne le taux d'occupation du livre en pourcentage."""
        if self.total_copies == 0:
            return 0
        borrowed = self.total_copies - self.available_copies
        return round((borrowed / self.total_copies) * 100, 1)


class Loan(models.Model):
    """Emprunt de livre."""

    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'En cours'
        RETURNED = 'RETURNED', 'Retourné'
        OVERDUE = 'OVERDUE', 'En retard'

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='loans',
        verbose_name='Livre'
    )
    borrower_name = models.CharField(
        max_length=200,
        verbose_name='Nom de l\'emprunteur'
    )
    borrower_email = models.EmailField(
        verbose_name='Email de l\'emprunteur'
    )
    library_card_number = models.CharField(
        max_length=20,
        validators=[validate_library_card],
        verbose_name='Numéro de carte',
        help_text='Format: BIB-XXXXXX'
    )
    loan_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date d\'emprunt'
    )
    due_date = models.DateTimeField(
        verbose_name='Date de retour prévue'
    )
    return_date = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name='Date de retour effective'
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE,
        verbose_name='Statut'
    )
    notes = models.TextField(
        blank=True,
        verbose_name='Notes'
    )

    class Meta:
        verbose_name = 'Emprunt'
        verbose_name_plural = 'Emprunts'
        ordering = ['-loan_date']

    def __str__(self):
        return f"{self.book.title} - {self.borrower_name}"

    def save(self, *args, **kwargs):
        # Calculer la date de retour prévue si non définie
        if not self.due_date:
            loan_duration = getattr(settings, 'LOAN_DURATION_DAYS', 14)
            self.due_date = timezone.now() + timedelta(days=loan_duration)
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        """Vérifie si l'emprunt est en retard."""
        if self.status == self.Status.RETURNED:
            return False
        return timezone.now() > self.due_date

    def days_overdue(self):
        """Retourne le nombre de jours de retard."""
        if not self.is_overdue:
            return 0
        delta = timezone.now() - self.due_date
        return delta.days

    def calculate_penalty(self):
        """Calcule la pénalité de retard en euros."""
        days = self.days_overdue()
        penalty_per_day = getattr(settings, 'PENALTY_PER_DAY', 0.50)
        return round(days * penalty_per_day, 2)

    def mark_returned(self):
        """Marque l'emprunt comme retourné."""
        self.status = self.Status.RETURNED
        self.return_date = timezone.now()
        self.save(update_fields=['status', 'return_date'])

    def extend_loan(self, days=7):
        """Prolonge l'emprunt d'un nombre de jours."""
        if self.status != self.Status.RETURNED:
            self.due_date += timedelta(days=days)
            self.save(update_fields=['due_date'])
            return True
        return False

    @classmethod
    def get_active_loans_for_user(cls, library_card_number):
        """Retourne les emprunts actifs pour un utilisateur."""
        return cls.objects.filter(
            library_card_number=library_card_number,
            status=cls.Status.ACTIVE
        )

    @classmethod
    def user_can_borrow(cls, library_card_number):
        """Vérifie si l'utilisateur peut encore emprunter."""
        max_loans = getattr(settings, 'MAX_LOANS_PER_USER', 5)
        active_count = cls.get_active_loans_for_user(library_card_number).count()
        return active_count < max_loans
