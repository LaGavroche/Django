"""
Formulaires pour l'application library.
"""
from django import forms
from django.conf import settings
from django.core.exceptions import ValidationError

from .models import Loan, Book, Category, Author


class LoanForm(forms.ModelForm):
    """Formulaire de création d'emprunt."""

    class Meta:
        model = Loan
        fields = ['book', 'borrower_name', 'borrower_email', 'library_card_number', 'notes']
        widgets = {
            'book': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
            }),
            'borrower_name': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Nom complet'
            }),
            'borrower_email': forms.EmailInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'email@exemple.com'
            }),
            'library_card_number': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'BIB-123456'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': 3,
                'placeholder': 'Notes optionnelles...'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrer pour n'afficher que les livres disponibles
        self.fields['book'].queryset = Book.objects.filter(available_copies__gt=0)
        self.fields['book'].empty_label = "-- Sélectionner un livre --"

    def clean_library_card_number(self):
        card_number = self.cleaned_data.get('library_card_number')
        if card_number:
            # Vérifier la limite d'emprunts
            if not Loan.user_can_borrow(card_number):
                max_loans = getattr(settings, 'MAX_LOANS_PER_USER', 5)
                raise ValidationError(
                    f"Cet utilisateur a atteint la limite de {max_loans} emprunts actifs."
                )
        return card_number

    def clean_book(self):
        book = self.cleaned_data.get('book')
        if book and not book.is_available():
            raise ValidationError("Ce livre n'est plus disponible.")
        return book


class BookSearchForm(forms.Form):
    """Formulaire de recherche de livres."""

    query = forms.CharField(
        required=False,
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Rechercher par titre, auteur, ISBN...'
        })
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="Toutes les catégories",
        widget=forms.Select(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
        })
    )
    author = forms.ModelChoiceField(
        queryset=Author.objects.all(),
        required=False,
        empty_label="Tous les auteurs",
        widget=forms.Select(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
        })
    )
    language = forms.ChoiceField(
        choices=[('', 'Toutes les langues')] + Book.LANGUAGE_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
        })
    )
    available_only = forms.BooleanField(
        required=False,
        label='Disponibles uniquement',
        widget=forms.CheckboxInput(attrs={
            'class': 'h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded'
        })
    )


class ReturnBookForm(forms.Form):
    """Formulaire de retour de livre."""

    loan_id = forms.IntegerField(widget=forms.HiddenInput())
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'rows': 2,
            'placeholder': 'Notes de retour (état du livre, etc.)...'
        })
    )

    def clean_loan_id(self):
        loan_id = self.cleaned_data.get('loan_id')
        try:
            loan = Loan.objects.get(pk=loan_id)
            if loan.status == Loan.Status.RETURNED:
                raise ValidationError("Cet emprunt a déjà été retourné.")
        except Loan.DoesNotExist:
            raise ValidationError("Emprunt non trouvé.")
        return loan_id


class ContactForm(forms.Form):
    """Formulaire de contact."""

    name = forms.CharField(
        max_length=100,
        label='Nom',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Votre nom'
        })
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'votre@email.com'
        })
    )
    subject = forms.CharField(
        max_length=200,
        label='Sujet',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Sujet de votre message'
        })
    )
    message = forms.CharField(
        label='Message',
        widget=forms.Textarea(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'rows': 5,
            'placeholder': 'Votre message...'
        })
    )


class LoanSearchForm(forms.Form):
    """Formulaire de recherche d'emprunts."""

    library_card_number = forms.CharField(
        required=False,
        max_length=20,
        label='Numéro de carte',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'BIB-XXXXXX'
        })
    )
    borrower_name = forms.CharField(
        required=False,
        max_length=200,
        label='Nom de l\'emprunteur',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Nom...'
        })
    )
    status = forms.ChoiceField(
        choices=[('', 'Tous les statuts')] + list(Loan.Status.choices),
        required=False,
        label='Statut',
        widget=forms.Select(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
        })
    )
