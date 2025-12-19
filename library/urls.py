from django.urls import path
from . import views
from .views import *

urlpatterns = [
    path('', views.home, name='home'),  
    path('register/', register, name='register'),
    path('login/', user_login, name='login'),
    path('logout/', user_logout, name='logout'),
    path('dashboard/', dashboard, name='dashboard'),
    path('librarian-dashboard/', librarian_dashboard, name='librarian_dashboard'),
    path('student-dashboard/', student_dashboard, name='student_dashboard'),
    path('add_book/', add_book, name='add_book'),
    path('manage_books/', manage_books, name='manage_books'),
    path('view_books/', view_books, name='view_books'),  # Correct view for viewing books
    path('request_book/<int:book_id>/', request_book, name='request_book'),
    path('manage_requests/', manage_requests, name='manage_requests'),
    path('approve_request/<int:request_id>/', approve_request, name='approve_request'),
    path('reject_request/<int:request_id>/', reject_request, name='reject_request'),
    path('issue_book/<int:request_id>/', issue_book, name='issue_book'),
    path('my_issued_books/', my_issued_books, name='my_issued_books'),
    path('issued_books_summary/', issued_books_summary, name='issued_books_summary'),
    path('mark_damaged/<int:issued_id>/', mark_damaged, name='mark_damaged'),
    path('library_summary/', library_summary, name='library_summary'),

]
