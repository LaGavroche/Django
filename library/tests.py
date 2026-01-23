"""
Tests unitaires pour l'application library.
"""
from datetime import timedelta
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from django.core.exceptions import ValidationError

from .models import Category, Author, Book, Loan
from .validators import validate_isbn13, validate_publication_year, validate_library_card
from .forms import LoanForm, BookSearchForm


class ValidatorTests(TestCase):
    """Tests des validateurs personnalisés."""

    def test_validate_isbn13_valid(self):
        """Test ISBN-13 valide."""
        # ISBN valides
        valid_isbns = [
            '9782070360024',
            '978-2-07-036002-4',
            '9780321125217',
        ]
        for isbn in valid_isbns:
            try:
                validate_isbn13(isbn)
            except ValidationError:
                self.fail(f"ISBN valide rejeté: {isbn}")

    def test_validate_isbn13_invalid_length(self):
        """Test ISBN-13 avec longueur invalide."""
        with self.assertRaises(ValidationError) as context:
            validate_isbn13('978207036002')  # 12 chiffres
        self.assertEqual(context.exception.code, 'invalid_length')

    def test_validate_isbn13_invalid_prefix(self):
        """Test ISBN-13 avec préfixe invalide."""
        with self.assertRaises(ValidationError) as context:
            validate_isbn13('9772070360024')  # Commence par 977
        self.assertEqual(context.exception.code, 'invalid_prefix')

    def test_validate_isbn13_invalid_checksum(self):
        """Test ISBN-13 avec checksum invalide."""
        with self.assertRaises(ValidationError) as context:
            validate_isbn13('9782070360025')  # Checksum incorrect
        self.assertEqual(context.exception.code, 'invalid_checksum')

    def test_validate_publication_year_valid(self):
        """Test année de publication valide."""
        current_year = timezone.now().year
        valid_years = [1450, 1800, 2000, current_year]
        for year in valid_years:
            try:
                validate_publication_year(year)
            except ValidationError:
                self.fail(f"Année valide rejetée: {year}")

    def test_validate_publication_year_too_early(self):
        """Test année de publication trop ancienne."""
        with self.assertRaises(ValidationError) as context:
            validate_publication_year(1449)
        self.assertEqual(context.exception.code, 'year_too_early')

    def test_validate_publication_year_future(self):
        """Test année de publication dans le futur."""
        future_year = timezone.now().year + 1
        with self.assertRaises(ValidationError) as context:
            validate_publication_year(future_year)
        self.assertEqual(context.exception.code, 'year_in_future')

    def test_validate_library_card_valid(self):
        """Test numéro de carte valide."""
        valid_cards = ['BIB-123456', 'BIB-000000', 'BIB-999999']
        for card in valid_cards:
            try:
                validate_library_card(card)
            except ValidationError:
                self.fail(f"Carte valide rejetée: {card}")

    def test_validate_library_card_invalid(self):
        """Test numéro de carte invalide."""
        invalid_cards = ['BIB123456', 'BIB-12345', 'BIB-1234567', 'ABC-123456']
        for card in invalid_cards:
            with self.assertRaises(ValidationError):
                validate_library_card(card)


class CategoryModelTests(TestCase):
    """Tests du modèle Category."""

    def test_category_creation(self):
        """Test création d'une catégorie."""
        category = Category.objects.create(
            name='Roman',
            description='Livres de fiction'
        )
        self.assertEqual(str(category), 'Roman')
        self.assertEqual(category.book_count, 0)

    def test_category_unique_name(self):
        """Test unicité du nom de catégorie."""
        Category.objects.create(name='Roman')
        with self.assertRaises(Exception):
            Category.objects.create(name='Roman')


class AuthorModelTests(TestCase):
    """Tests du modèle Author."""

    def test_author_creation(self):
        """Test création d'un auteur."""
        author = Author.objects.create(
            first_name='Victor',
            last_name='Hugo',
            nationality='Française'
        )
        self.assertEqual(str(author), 'Victor Hugo')
        self.assertEqual(author.full_name, 'Victor Hugo')
        self.assertTrue(author.is_alive)  # Pas de date de décès

    def test_author_deceased(self):
        """Test auteur décédé."""
        author = Author.objects.create(
            first_name='Victor',
            last_name='Hugo',
            birth_date='1802-02-26',
            death_date='1885-05-22'
        )
        self.assertFalse(author.is_alive)


class BookModelTests(TestCase):
    """Tests du modèle Book."""

    def setUp(self):
        """Configuration des données de test."""
        self.author = Author.objects.create(
            first_name='Victor',
            last_name='Hugo'
        )
        self.category = Category.objects.create(name='Roman')

    def test_book_creation(self):
        """Test création d'un livre."""
        book = Book.objects.create(
            title='Les Misérables',
            isbn='9782070409228',
            publication_year=1862,
            author=self.author,
            category=self.category,
            total_copies=3,
            available_copies=3
        )
        self.assertEqual(str(book), 'Les Misérables - Victor Hugo')
        self.assertTrue(book.is_available())

    def test_book_decrement_copies(self):
        """Test décrémentation des copies."""
        book = Book.objects.create(
            title='Test',
            isbn='9782070409228',
            publication_year=2000,
            author=self.author,
            total_copies=2,
            available_copies=2
        )
        self.assertTrue(book.decrement_copies())
        self.assertEqual(book.available_copies, 1)
        self.assertTrue(book.decrement_copies())
        self.assertEqual(book.available_copies, 0)
        self.assertFalse(book.decrement_copies())  # Plus de copies

    def test_book_increment_copies(self):
        """Test incrémentation des copies."""
        book = Book.objects.create(
            title='Test',
            isbn='9782070409228',
            publication_year=2000,
            author=self.author,
            total_copies=2,
            available_copies=0
        )
        self.assertTrue(book.increment_copies())
        self.assertEqual(book.available_copies, 1)
        self.assertTrue(book.increment_copies())
        self.assertEqual(book.available_copies, 2)
        self.assertFalse(book.increment_copies())  # Maximum atteint

    def test_book_occupation_rate(self):
        """Test calcul du taux d'occupation."""
        book = Book.objects.create(
            title='Test',
            isbn='9782070409228',
            publication_year=2000,
            author=self.author,
            total_copies=4,
            available_copies=1
        )
        self.assertEqual(book.occupation_rate, 75.0)


class LoanModelTests(TestCase):
    """Tests du modèle Loan."""

    def setUp(self):
        """Configuration des données de test."""
        self.author = Author.objects.create(
            first_name='Victor',
            last_name='Hugo'
        )
        self.book = Book.objects.create(
            title='Les Misérables',
            isbn='9782070409228',
            publication_year=1862,
            author=self.author,
            total_copies=3,
            available_copies=3
        )

    def test_loan_creation(self):
        """Test création d'un emprunt."""
        loan = Loan.objects.create(
            book=self.book,
            borrower_name='Jean Dupont',
            borrower_email='jean@example.com',
            library_card_number='BIB-123456'
        )
        self.assertEqual(str(loan), 'Les Misérables - Jean Dupont')
        self.assertEqual(loan.status, Loan.Status.ACTIVE)
        self.assertIsNotNone(loan.due_date)

    def test_loan_overdue(self):
        """Test emprunt en retard."""
        loan = Loan.objects.create(
            book=self.book,
            borrower_name='Jean Dupont',
            borrower_email='jean@example.com',
            library_card_number='BIB-123456',
            due_date=timezone.now() - timedelta(days=5)
        )
        self.assertTrue(loan.is_overdue)
        self.assertEqual(loan.days_overdue(), 5)
        self.assertEqual(loan.calculate_penalty(), 2.50)  # 5 * 0.50

    def test_loan_not_overdue(self):
        """Test emprunt pas en retard."""
        loan = Loan.objects.create(
            book=self.book,
            borrower_name='Jean Dupont',
            borrower_email='jean@example.com',
            library_card_number='BIB-123456',
            due_date=timezone.now() + timedelta(days=5)
        )
        self.assertFalse(loan.is_overdue)
        self.assertEqual(loan.days_overdue(), 0)
        self.assertEqual(loan.calculate_penalty(), 0)

    def test_loan_mark_returned(self):
        """Test marquer un emprunt comme retourné."""
        loan = Loan.objects.create(
            book=self.book,
            borrower_name='Jean Dupont',
            borrower_email='jean@example.com',
            library_card_number='BIB-123456'
        )
        loan.mark_returned()
        self.assertEqual(loan.status, Loan.Status.RETURNED)
        self.assertIsNotNone(loan.return_date)

    def test_loan_extend(self):
        """Test prolongation d'un emprunt."""
        original_due_date = timezone.now() + timedelta(days=7)
        loan = Loan.objects.create(
            book=self.book,
            borrower_name='Jean Dupont',
            borrower_email='jean@example.com',
            library_card_number='BIB-123456',
            due_date=original_due_date
        )
        loan.extend_loan(7)
        self.assertEqual(
            loan.due_date.date(),
            (original_due_date + timedelta(days=7)).date()
        )


class ViewTests(TestCase):
    """Tests des vues."""

    def setUp(self):
        """Configuration des données de test."""
        self.client = Client()
        self.author = Author.objects.create(
            first_name='Victor',
            last_name='Hugo'
        )
        self.category = Category.objects.create(name='Roman')
        self.book = Book.objects.create(
            title='Les Misérables',
            isbn='9782070409228',
            publication_year=1862,
            author=self.author,
            category=self.category,
            total_copies=3,
            available_copies=3
        )

    def test_home_view(self):
        """Test page d'accueil."""
        response = self.client.get(reverse('library:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Bibliothèque')

    def test_book_list_view(self):
        """Test liste des livres."""
        response = self.client.get(reverse('library:book_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Les Misérables')

    def test_book_detail_view(self):
        """Test détail d'un livre."""
        response = self.client.get(
            reverse('library:book_detail', kwargs={'pk': self.book.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Les Misérables')
        self.assertContains(response, 'Victor Hugo')

    def test_author_list_view(self):
        """Test liste des auteurs."""
        response = self.client.get(reverse('library:author_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Victor Hugo')

    def test_author_detail_view(self):
        """Test détail d'un auteur."""
        response = self.client.get(
            reverse('library:author_detail', kwargs={'pk': self.author.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Victor Hugo')

    def test_loan_list_view(self):
        """Test liste des emprunts."""
        response = self.client.get(reverse('library:loan_list'))
        self.assertEqual(response.status_code, 200)

    def test_loan_create_view_get(self):
        """Test formulaire de création d'emprunt (GET)."""
        response = self.client.get(reverse('library:loan_create'))
        self.assertEqual(response.status_code, 200)

    def test_loan_create_view_post(self):
        """Test création d'emprunt (POST)."""
        response = self.client.post(reverse('library:loan_create'), {
            'book': self.book.pk,
            'borrower_name': 'Jean Dupont',
            'borrower_email': 'jean@example.com',
            'library_card_number': 'BIB-123456',
        })
        self.assertEqual(response.status_code, 302)  # Redirect
        self.assertEqual(Loan.objects.count(), 1)

    def test_dashboard_view(self):
        """Test tableau de bord."""
        response = self.client.get(reverse('library:dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_export_csv_view(self):
        """Test export CSV."""
        response = self.client.get(reverse('library:export_books_csv'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')


class FormTests(TestCase):
    """Tests des formulaires."""

    def setUp(self):
        """Configuration des données de test."""
        self.author = Author.objects.create(
            first_name='Victor',
            last_name='Hugo'
        )
        self.book = Book.objects.create(
            title='Les Misérables',
            isbn='9782070409228',
            publication_year=1862,
            author=self.author,
            total_copies=3,
            available_copies=3
        )

    def test_loan_form_valid(self):
        """Test formulaire d'emprunt valide."""
        form = LoanForm(data={
            'book': self.book.pk,
            'borrower_name': 'Jean Dupont',
            'borrower_email': 'jean@example.com',
            'library_card_number': 'BIB-123456',
        })
        self.assertTrue(form.is_valid())

    def test_loan_form_invalid_card(self):
        """Test formulaire d'emprunt avec carte invalide."""
        form = LoanForm(data={
            'book': self.book.pk,
            'borrower_name': 'Jean Dupont',
            'borrower_email': 'jean@example.com',
            'library_card_number': 'INVALID',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('library_card_number', form.errors)

    def test_loan_form_unavailable_book(self):
        """Test formulaire d'emprunt avec livre indisponible."""
        self.book.available_copies = 0
        self.book.save()

        form = LoanForm(data={
            'book': self.book.pk,
            'borrower_name': 'Jean Dupont',
            'borrower_email': 'jean@example.com',
            'library_card_number': 'BIB-123456',
        })
        # Le livre ne devrait pas être dans les choix
        self.assertNotIn(self.book, form.fields['book'].queryset)

    def test_book_search_form_valid(self):
        """Test formulaire de recherche valide."""
        form = BookSearchForm(data={
            'query': 'Misérables',
            'available_only': True,
        })
        self.assertTrue(form.is_valid())
