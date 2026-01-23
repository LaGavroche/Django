"""
Configuration des URLs pour l'application library.
"""
from django.urls import path
from . import views

app_name = 'library'

urlpatterns = [
    # Pages statiques
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),

    # Livres
    path('books/', views.book_list, name='book_list'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
    path('books/search/', views.book_search, name='book_search'),
    path('books/category/<int:pk>/', views.books_by_category, name='books_by_category'),
    path('books/author/<int:pk>/', views.books_by_author, name='books_by_author'),

    # Auteurs
    path('authors/', views.author_list, name='author_list'),
    path('authors/<int:pk>/', views.author_detail, name='author_detail'),

    # Emprunts
    path('loans/', views.loan_list, name='loan_list'),
    path('loans/overdue/', views.overdue_loans, name='overdue_loans'),
    path('loans/history/', views.loan_history, name='loan_history'),
    path('loans/new/', views.loan_create, name='loan_create'),
    path('loans/<int:pk>/return/', views.loan_return, name='loan_return'),

    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Export
    path('export/books/csv/', views.export_books_csv, name='export_books_csv'),
]
