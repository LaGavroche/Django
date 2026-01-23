"""
Validateurs personnalisés pour l'application library.
"""
import re
from datetime import date
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def validate_isbn13(value):
    """
    Valide le format ISBN-13.
    L'ISBN-13 doit avoir exactement 13 chiffres et un checksum valide.
    """
    # Supprimer les tirets et espaces
    isbn = re.sub(r'[-\s]', '', value)

    # Vérifier la longueur
    if len(isbn) != 13:
        raise ValidationError(
            _('L\'ISBN doit contenir exactement 13 chiffres. Reçu: %(length)s chiffres.'),
            params={'length': len(isbn)},
            code='invalid_length'
        )

    # Vérifier que ce sont tous des chiffres
    if not isbn.isdigit():
        raise ValidationError(
            _('L\'ISBN ne doit contenir que des chiffres.'),
            code='invalid_characters'
        )

    # Vérifier le préfixe (978 ou 979)
    if not isbn.startswith(('978', '979')):
        raise ValidationError(
            _('L\'ISBN-13 doit commencer par 978 ou 979.'),
            code='invalid_prefix'
        )

    # Calculer et vérifier le checksum
    total = 0
    for i, digit in enumerate(isbn[:-1]):
        if i % 2 == 0:
            total += int(digit)
        else:
            total += int(digit) * 3

    check_digit = (10 - (total % 10)) % 10

    if check_digit != int(isbn[-1]):
        raise ValidationError(
            _('Le chiffre de contrôle de l\'ISBN est invalide.'),
            code='invalid_checksum'
        )


def validate_publication_year(value):
    """
    Valide l'année de publication.
    Doit être entre 1450 (invention de l'imprimerie) et l'année courante.
    """
    current_year = date.today().year

    if value < 1450:
        raise ValidationError(
            _('L\'année de publication ne peut pas être antérieure à 1450 '
              '(invention de l\'imprimerie).'),
            code='year_too_early'
        )

    if value > current_year:
        raise ValidationError(
            _('L\'année de publication ne peut pas être dans le futur. '
              'Année maximale: %(year)s.'),
            params={'year': current_year},
            code='year_in_future'
        )


def validate_library_card(value):
    """
    Valide le numéro de carte de bibliothèque.
    Format attendu: BIB-XXXXXX (où X est un chiffre)
    """
    pattern = r'^BIB-\d{6}$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('Le numéro de carte doit être au format BIB-XXXXXX '
              '(ex: BIB-123456).'),
            code='invalid_card_format'
        )
