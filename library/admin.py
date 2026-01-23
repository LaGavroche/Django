"""
Configuration de l'interface d'administration Django.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Count

from .models import Category, Author, Book, Loan


class BookInline(admin.TabularInline):
    """Inline pour afficher les livres d'un auteur."""
    model = Book
    extra = 0
    fields = ['title', 'isbn', 'publication_year', 'available_copies', 'total_copies']
    readonly_fields = ['title', 'isbn', 'publication_year']
    show_change_link = True
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


class LoanInline(admin.TabularInline):
    """Inline pour afficher les emprunts actifs d'un livre."""
    model = Loan
    extra = 0
    fields = ['borrower_name', 'borrower_email', 'loan_date', 'due_date', 'status']
    readonly_fields = ['borrower_name', 'borrower_email', 'loan_date', 'due_date', 'status']
    show_change_link = True
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(status__in=[Loan.Status.ACTIVE, Loan.Status.OVERDUE])


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Administration des catégories."""
    list_display = ['name', 'book_count', 'description_short']
    search_fields = ['name', 'description']
    ordering = ['name']

    def book_count(self, obj):
        return obj.books.count()
    book_count.short_description = 'Nombre de livres'

    def description_short(self, obj):
        if obj.description:
            return obj.description[:100] + '...' if len(obj.description) > 100 else obj.description
        return '-'
    description_short.short_description = 'Description'


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    """Administration des auteurs."""
    list_display = ['last_name', 'first_name', 'nationality', 'birth_date', 'book_count', 'is_alive_display']
    list_filter = ['nationality']
    search_fields = ['first_name', 'last_name', 'nationality']
    ordering = ['last_name', 'first_name']
    inlines = [BookInline]

    fieldsets = (
        ('Informations personnelles', {
            'fields': ('first_name', 'last_name', 'nationality', 'photo')
        }),
        ('Dates', {
            'fields': ('birth_date', 'death_date')
        }),
        ('Informations complémentaires', {
            'fields': ('biography', 'website'),
            'classes': ('collapse',)
        }),
    )

    def book_count(self, obj):
        return obj.books.count()
    book_count.short_description = 'Livres'

    def is_alive_display(self, obj):
        if obj.is_alive:
            return format_html('<span style="color: green;">Vivant</span>')
        return format_html('<span style="color: gray;">Décédé</span>')
    is_alive_display.short_description = 'Statut'


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    """Administration des livres."""
    list_display = [
        'title', 'author', 'category', 'publication_year',
        'availability_display', 'occupation_rate_display', 'added_date'
    ]
    list_filter = ['category', 'language', 'publication_year', 'author']
    search_fields = ['title', 'isbn', 'author__first_name', 'author__last_name', 'publisher']
    ordering = ['-added_date']
    inlines = [LoanInline]
    date_hierarchy = 'added_date'
    actions = ['mark_unavailable', 'mark_available']

    fieldsets = (
        ('Informations principales', {
            'fields': ('title', 'isbn', 'author', 'category')
        }),
        ('Détails de publication', {
            'fields': ('publication_year', 'publisher', 'language', 'pages')
        }),
        ('Stock', {
            'fields': ('available_copies', 'total_copies')
        }),
        ('Médias', {
            'fields': ('cover_image', 'description'),
            'classes': ('collapse',)
        }),
    )

    def availability_display(self, obj):
        if obj.is_available():
            return format_html(
                '<span style="color: green;">{}/{}</span>',
                obj.available_copies, obj.total_copies
            )
        return format_html(
            '<span style="color: red;">0/{}</span>',
            obj.total_copies
        )
    availability_display.short_description = 'Disponibilité'

    def occupation_rate_display(self, obj):
        rate = obj.occupation_rate
        if rate >= 80:
            color = 'red'
        elif rate >= 50:
            color = 'orange'
        else:
            color = 'green'
        return format_html('<span style="color: {};">{}%</span>', color, rate)
    occupation_rate_display.short_description = 'Taux d\'occupation'

    @admin.action(description='Marquer comme indisponible (0 exemplaires)')
    def mark_unavailable(self, request, queryset):
        queryset.update(available_copies=0)
        self.message_user(request, f'{queryset.count()} livre(s) marqué(s) comme indisponible(s).')

    @admin.action(description='Restaurer la disponibilité (= total)')
    def mark_available(self, request, queryset):
        for book in queryset:
            book.available_copies = book.total_copies
            book.save()
        self.message_user(request, f'{queryset.count()} livre(s) restauré(s).')


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    """Administration des emprunts."""
    list_display = [
        'book', 'borrower_name', 'library_card_number',
        'loan_date', 'due_date', 'status_display', 'penalty_display'
    ]
    list_filter = ['status', 'loan_date', 'due_date']
    search_fields = ['book__title', 'borrower_name', 'borrower_email', 'library_card_number']
    ordering = ['-loan_date']
    date_hierarchy = 'loan_date'
    actions = ['mark_as_returned', 'extend_loan_7_days']
    readonly_fields = ['loan_date', 'penalty_display']

    fieldsets = (
        ('Livre', {
            'fields': ('book',)
        }),
        ('Emprunteur', {
            'fields': ('borrower_name', 'borrower_email', 'library_card_number')
        }),
        ('Dates', {
            'fields': ('loan_date', 'due_date', 'return_date')
        }),
        ('Statut', {
            'fields': ('status', 'penalty_display', 'notes')
        }),
    )

    def status_display(self, obj):
        colors = {
            Loan.Status.ACTIVE: 'blue',
            Loan.Status.RETURNED: 'green',
            Loan.Status.OVERDUE: 'red',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, obj.get_status_display()
        )
    status_display.short_description = 'Statut'

    def penalty_display(self, obj):
        penalty = obj.calculate_penalty()
        if penalty > 0:
            return format_html(
                '<span style="color: red; font-weight: bold;">{:.2f} €</span>',
                penalty
            )
        return format_html('<span style="color: green;">0.00 €</span>')
    penalty_display.short_description = 'Pénalité'

    @admin.action(description='Marquer comme retourné')
    def mark_as_returned(self, request, queryset):
        count = 0
        for loan in queryset.filter(status__in=[Loan.Status.ACTIVE, Loan.Status.OVERDUE]):
            loan.mark_returned()
            count += 1
        self.message_user(request, f'{count} emprunt(s) marqué(s) comme retourné(s).')

    @admin.action(description='Prolonger de 7 jours')
    def extend_loan_7_days(self, request, queryset):
        count = 0
        for loan in queryset.exclude(status=Loan.Status.RETURNED):
            loan.extend_loan(7)
            count += 1
        self.message_user(request, f'{count} emprunt(s) prolongé(s) de 7 jours.')


# Personnalisation du site admin
admin.site.site_header = 'Bibliothèque Municipale - Administration'
admin.site.site_title = 'Bibliothèque Admin'
admin.site.index_title = 'Gestion de la Bibliothèque'
