"""
Vues pour l'application library.
"""
import csv
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Q, Count, Avg, Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone
from django.urls import reverse_lazy
from django.core.paginator import Paginator

from .models import Book, Author, Category, Loan
from .forms import (
    LoanForm, BookSearchForm, ReturnBookForm,
    ContactForm, LoanSearchForm
)


# =============================================================================
# Pages statiques
# =============================================================================

def home_view(request):
    """Page d'accueil avec statistiques résumées."""
    context = {
        'total_books': Book.objects.count(),
        'total_authors': Author.objects.count(),
        'total_categories': Category.objects.count(),
        'active_loans': Loan.objects.filter(status=Loan.Status.ACTIVE).count(),
        'overdue_loans': Loan.objects.filter(status=Loan.Status.OVERDUE).count(),
        'recent_books': Book.objects.order_by('-added_date')[:6],
        'popular_categories': Category.objects.annotate(
            book_count=Count('books')
        ).order_by('-book_count')[:5],
    }
    return render(request, 'library/pages/home.html', context)


def about_view(request):
    """Page À propos."""
    return render(request, 'library/pages/about.html')


def contact_view(request):
    """Page de contact."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            # En production, envoyer l'email ici
            messages.success(request, 'Votre message a été envoyé avec succès.')
            return redirect('library:contact')
    else:
        form = ContactForm()
    return render(request, 'library/pages/contact.html', {'form': form})


# =============================================================================
# Vues Livres (fonctions)
# =============================================================================

def book_list(request):
    """Liste des livres avec pagination et filtres."""
    books = Book.objects.select_related('author', 'category').all()
    form = BookSearchForm(request.GET)

    if form.is_valid():
        query = form.cleaned_data.get('query')
        category = form.cleaned_data.get('category')
        author = form.cleaned_data.get('author')
        language = form.cleaned_data.get('language')
        available_only = form.cleaned_data.get('available_only')

        if query:
            books = books.filter(
                Q(title__icontains=query) |
                Q(isbn__icontains=query) |
                Q(author__first_name__icontains=query) |
                Q(author__last_name__icontains=query) |
                Q(publisher__icontains=query)
            )
        if category:
            books = books.filter(category=category)
        if author:
            books = books.filter(author=author)
        if language:
            books = books.filter(language=language)
        if available_only:
            books = books.filter(available_copies__gt=0)

    paginator = Paginator(books, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'form': form,
        'total_count': books.count(),
    }
    return render(request, 'library/books/book_list.html', context)


def book_detail(request, pk):
    """Détail d'un livre."""
    book = get_object_or_404(
        Book.objects.select_related('author', 'category'),
        pk=pk
    )
    active_loans = book.get_active_loans()
    related_books = Book.objects.filter(
        category=book.category
    ).exclude(pk=pk)[:4]

    context = {
        'book': book,
        'active_loans': active_loans,
        'related_books': related_books,
    }
    return render(request, 'library/books/book_detail.html', context)


def book_search(request):
    """Page de recherche avancée."""
    form = BookSearchForm(request.GET or None)
    books = None

    if request.GET and form.is_valid():
        books = Book.objects.select_related('author', 'category').all()

        query = form.cleaned_data.get('query')
        category = form.cleaned_data.get('category')
        author = form.cleaned_data.get('author')
        language = form.cleaned_data.get('language')
        available_only = form.cleaned_data.get('available_only')

        if query:
            books = books.filter(
                Q(title__icontains=query) |
                Q(isbn__icontains=query) |
                Q(author__first_name__icontains=query) |
                Q(author__last_name__icontains=query)
            )
        if category:
            books = books.filter(category=category)
        if author:
            books = books.filter(author=author)
        if language:
            books = books.filter(language=language)
        if available_only:
            books = books.filter(available_copies__gt=0)

        paginator = Paginator(books, 10)
        page_number = request.GET.get('page')
        books = paginator.get_page(page_number)

    context = {
        'form': form,
        'books': books,
    }
    return render(request, 'library/books/book_search.html', context)


def books_by_category(request, pk):
    """Liste des livres par catégorie."""
    category = get_object_or_404(Category, pk=pk)
    books = Book.objects.filter(category=category).select_related('author')

    paginator = Paginator(books, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'category': category,
        'page_obj': page_obj,
    }
    return render(request, 'library/books/books_by_category.html', context)


def books_by_author(request, pk):
    """Liste des livres par auteur."""
    author = get_object_or_404(Author, pk=pk)
    books = author.books.select_related('category').all()

    paginator = Paginator(books, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'author': author,
        'page_obj': page_obj,
    }
    return render(request, 'library/books/books_by_author.html', context)


# =============================================================================
# Vues Auteurs
# =============================================================================

def author_list(request):
    """Liste des auteurs."""
    authors = Author.objects.annotate(
        book_count=Count('books')
    ).order_by('last_name', 'first_name')

    query = request.GET.get('q')
    if query:
        authors = authors.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(nationality__icontains=query)
        )

    paginator = Paginator(authors, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
    }
    return render(request, 'library/authors/author_list.html', context)


def author_detail(request, pk):
    """Détail d'un auteur."""
    author = get_object_or_404(Author, pk=pk)
    books = author.books.select_related('category').all()

    context = {
        'author': author,
        'books': books,
    }
    return render(request, 'library/authors/author_detail.html', context)


# =============================================================================
# Vues Emprunts
# =============================================================================

def loan_list(request):
    """Liste des emprunts actifs."""
    loans = Loan.objects.filter(
        status__in=[Loan.Status.ACTIVE, Loan.Status.OVERDUE]
    ).select_related('book', 'book__author').order_by('-loan_date')

    form = LoanSearchForm(request.GET)
    if form.is_valid():
        card = form.cleaned_data.get('library_card_number')
        name = form.cleaned_data.get('borrower_name')
        status = form.cleaned_data.get('status')

        if card:
            loans = loans.filter(library_card_number__icontains=card)
        if name:
            loans = loans.filter(borrower_name__icontains=name)
        if status:
            loans = loans.filter(status=status)

    paginator = Paginator(loans, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'form': form,
    }
    return render(request, 'library/loans/loan_list.html', context)


def overdue_loans(request):
    """Liste des emprunts en retard."""
    loans = Loan.objects.filter(
        status__in=[Loan.Status.ACTIVE, Loan.Status.OVERDUE],
        due_date__lt=timezone.now()
    ).select_related('book', 'book__author').order_by('due_date')

    # Mettre à jour le statut en OVERDUE si nécessaire
    for loan in loans:
        if loan.status == Loan.Status.ACTIVE:
            loan.status = Loan.Status.OVERDUE
            loan.save(update_fields=['status'])

    paginator = Paginator(loans, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
    }
    return render(request, 'library/loans/overdue_loans.html', context)


def loan_history(request):
    """Historique complet des emprunts."""
    loans = Loan.objects.select_related(
        'book', 'book__author'
    ).order_by('-loan_date')

    form = LoanSearchForm(request.GET)
    if form.is_valid():
        card = form.cleaned_data.get('library_card_number')
        name = form.cleaned_data.get('borrower_name')
        status = form.cleaned_data.get('status')

        if card:
            loans = loans.filter(library_card_number__icontains=card)
        if name:
            loans = loans.filter(borrower_name__icontains=name)
        if status:
            loans = loans.filter(status=status)

    paginator = Paginator(loans, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'form': form,
    }
    return render(request, 'library/loans/loan_history.html', context)


def loan_create(request):
    """Création d'un nouvel emprunt."""
    if request.method == 'POST':
        form = LoanForm(request.POST)
        if form.is_valid():
            try:
                loan = form.save()
                messages.success(
                    request,
                    f'Emprunt créé avec succès. Date de retour prévue : {loan.due_date.strftime("%d/%m/%Y")}'
                )
                return redirect('library:loan_list')
            except Exception as e:
                messages.error(request, f'Erreur lors de la création : {str(e)}')
    else:
        # Pré-remplir avec un livre si passé en paramètre
        initial = {}
        book_id = request.GET.get('book')
        if book_id:
            initial['book'] = book_id
        form = LoanForm(initial=initial)

    context = {
        'form': form,
    }
    return render(request, 'library/loans/loan_form.html', context)


def loan_return(request, pk):
    """Retour d'un livre."""
    loan = get_object_or_404(Loan, pk=pk)

    if loan.status == Loan.Status.RETURNED:
        messages.warning(request, 'Cet emprunt a déjà été retourné.')
        return redirect('library:loan_list')

    if request.method == 'POST':
        form = ReturnBookForm(request.POST)
        if form.is_valid():
            notes = form.cleaned_data.get('notes')
            if notes:
                loan.notes = f"{loan.notes}\n[Retour] {notes}".strip()

            penalty = loan.calculate_penalty()
            loan.mark_returned()

            if penalty > 0:
                messages.warning(
                    request,
                    f'Livre retourné. Pénalité de retard : {penalty:.2f} €'
                )
            else:
                messages.success(request, 'Livre retourné avec succès.')

            return redirect('library:loan_list')
    else:
        form = ReturnBookForm(initial={'loan_id': pk})

    context = {
        'form': form,
        'loan': loan,
        'penalty': loan.calculate_penalty(),
    }
    return render(request, 'library/loans/loan_return.html', context)


# =============================================================================
# Dashboard et Statistiques
# =============================================================================

def dashboard_view(request):
    """Tableau de bord avec statistiques complètes."""
    now = timezone.now()

    # Statistiques générales
    stats = {
        'total_books': Book.objects.count(),
        'total_authors': Author.objects.count(),
        'total_categories': Category.objects.count(),
        'total_copies': Book.objects.aggregate(total=Sum('total_copies'))['total'] or 0,
        'available_copies': Book.objects.aggregate(total=Sum('available_copies'))['total'] or 0,
    }

    # Statistiques des emprunts
    loan_stats = {
        'total_loans': Loan.objects.count(),
        'active_loans': Loan.objects.filter(status=Loan.Status.ACTIVE).count(),
        'overdue_loans': Loan.objects.filter(
            status__in=[Loan.Status.ACTIVE, Loan.Status.OVERDUE],
            due_date__lt=now
        ).count(),
        'returned_loans': Loan.objects.filter(status=Loan.Status.RETURNED).count(),
    }

    # Top 5 des livres les plus empruntés
    popular_books = Book.objects.annotate(
        loan_count=Count('loans')
    ).order_by('-loan_count')[:5]

    # Emprunts par catégorie
    loans_by_category = Category.objects.annotate(
        loan_count=Count('books__loans')
    ).order_by('-loan_count')[:5]

    # Emprunts des 6 derniers mois
    six_months_ago = now - timezone.timedelta(days=180)
    monthly_loans = Loan.objects.filter(
        loan_date__gte=six_months_ago
    ).annotate(
        month=TruncMonth('loan_date')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')

    # Pénalités totales dues
    overdue_loans_list = Loan.objects.filter(
        status__in=[Loan.Status.ACTIVE, Loan.Status.OVERDUE],
        due_date__lt=now
    )
    total_penalties = sum(loan.calculate_penalty() for loan in overdue_loans_list)

    context = {
        'stats': stats,
        'loan_stats': loan_stats,
        'popular_books': popular_books,
        'loans_by_category': loans_by_category,
        'monthly_loans': list(monthly_loans),
        'total_penalties': total_penalties,
    }
    return render(request, 'library/pages/dashboard.html', context)


# =============================================================================
# Export CSV
# =============================================================================

def export_books_csv(request):
    """Exporter la liste des livres en CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="livres_bibliotheque.csv"'
    response.write('\ufeff')  # BOM UTF-8 pour Excel

    writer = csv.writer(response, delimiter=';')
    writer.writerow([
        'Titre', 'ISBN', 'Auteur', 'Catégorie', 'Année',
        'Langue', 'Éditeur', 'Pages', 'Disponibles', 'Total'
    ])

    books = Book.objects.select_related('author', 'category').all()
    for book in books:
        writer.writerow([
            book.title,
            book.isbn,
            str(book.author) if book.author else '',
            book.category.name if book.category else '',
            book.publication_year,
            book.get_language_display(),
            book.publisher,
            book.pages or '',
            book.available_copies,
            book.total_copies,
        ])

    return response


# =============================================================================
# Vues basées sur les classes (Generic Views)
# =============================================================================

class BookListView(ListView):
    """Vue liste des livres (class-based)."""
    model = Book
    template_name = 'library/books/book_list.html'
    context_object_name = 'books'
    paginate_by = 12

    def get_queryset(self):
        return Book.objects.select_related('author', 'category').order_by('-added_date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = BookSearchForm()
        context['total_count'] = self.get_queryset().count()
        return context


class BookDetailView(DetailView):
    """Vue détail d'un livre (class-based)."""
    model = Book
    template_name = 'library/books/book_detail.html'
    context_object_name = 'book'

    def get_queryset(self):
        return Book.objects.select_related('author', 'category')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['active_loans'] = self.object.get_active_loans()
        context['related_books'] = Book.objects.filter(
            category=self.object.category
        ).exclude(pk=self.object.pk)[:4]
        return context


class AuthorListView(ListView):
    """Vue liste des auteurs (class-based)."""
    model = Author
    template_name = 'library/authors/author_list.html'
    context_object_name = 'authors'
    paginate_by = 12

    def get_queryset(self):
        queryset = Author.objects.annotate(book_count=Count('books'))
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query)
            )
        return queryset.order_by('last_name', 'first_name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        return context


class AuthorDetailView(DetailView):
    """Vue détail d'un auteur (class-based)."""
    model = Author
    template_name = 'library/authors/author_detail.html'
    context_object_name = 'author'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['books'] = self.object.books.select_related('category').all()
        return context


class LoanCreateView(CreateView):
    """Vue création d'emprunt (class-based)."""
    model = Loan
    form_class = LoanForm
    template_name = 'library/loans/loan_form.html'
    success_url = reverse_lazy('library:loan_list')

    def get_initial(self):
        initial = super().get_initial()
        book_id = self.request.GET.get('book')
        if book_id:
            initial['book'] = book_id
        return initial

    def form_valid(self, form):
        messages.success(
            self.request,
            f'Emprunt créé avec succès.'
        )
        return super().form_valid(form)
