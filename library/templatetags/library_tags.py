"""
Filtres et tags personnalisés pour l'application library.
"""
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def days_overdue(loan):
    """
    Retourne le nombre de jours de retard d'un emprunt.

    Usage: {{ loan|days_overdue }}
    """
    return loan.days_overdue()


@register.filter
def format_isbn(isbn):
    """
    Formate un ISBN-13 avec des tirets.

    Usage: {{ book.isbn|format_isbn }}
    Ex: 9782070360024 -> 978-2-07-036002-4
    """
    if not isbn:
        return ''

    # Supprimer les tirets existants
    isbn = isbn.replace('-', '').replace(' ', '')

    if len(isbn) != 13:
        return isbn

    # Format: 978-X-XX-XXXXXX-X
    return f"{isbn[:3]}-{isbn[3]}-{isbn[4:6]}-{isbn[6:12]}-{isbn[12]}"


@register.filter
def loan_status_badge(status):
    """
    Retourne un badge HTML coloré selon le statut de l'emprunt.

    Usage: {{ loan.status|loan_status_badge }}
    """
    from library.models import Loan

    badges = {
        Loan.Status.ACTIVE: ('En cours', 'bg-blue-100 text-blue-800'),
        Loan.Status.RETURNED: ('Retourné', 'bg-green-100 text-green-800'),
        Loan.Status.OVERDUE: ('En retard', 'bg-red-100 text-red-800'),
    }

    label, classes = badges.get(status, ('Inconnu', 'bg-gray-100 text-gray-800'))

    return mark_safe(f'<span class="px-2 py-1 rounded text-xs font-medium {classes}">{label}</span>')


@register.filter
def penalty_amount(loan):
    """
    Retourne la pénalité formatée en euros.

    Usage: {{ loan|penalty_amount }}
    """
    penalty = loan.calculate_penalty()
    if penalty > 0:
        return f"{penalty:.2f} EUR"
    return "0.00 EUR"


@register.simple_tag
def availability_color(book):
    """
    Retourne une classe de couleur selon la disponibilité du livre.

    Usage: {% availability_color book %}
    """
    if not book.is_available():
        return 'text-red-600'
    elif book.available_copies <= 2:
        return 'text-orange-600'
    return 'text-green-600'


@register.inclusion_tag('library/components/book_card.html')
def book_card(book):
    """
    Affiche une carte de livre réutilisable.

    Usage: {% book_card book %}
    """
    return {'book': book}


@register.filter
def truncate_title(title, max_length=40):
    """
    Tronque un titre à une longueur maximale.

    Usage: {{ book.title|truncate_title:30 }}
    """
    if len(title) <= max_length:
        return title
    return title[:max_length-3] + '...'
