from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from .models import *
from django.contrib.auth.decorators import login_required

##################################################################

@login_required
def request_book(request, book_id):
    profile = Profile.objects.get(user=request.user)
    if profile.role != "student":
        return redirect('dashboard')  # Only students can request books

    book = Book.objects.get(id=book_id)
    existing_request = BookRequest.objects.filter(student=request.user, book=book, status='pending')

    if existing_request.exists():
        return render(request, 'student_dashboard.html', {'error': 'You already requested this book!'})

    BookRequest.objects.create(student=request.user, book=book)
    return redirect('view_books')


@login_required
def view_books(request):
    books = Book.objects.all()
    return render(request, 'view_books.html', {'books': books})

    
@login_required
def manage_books(request):
    profile = Profile.objects.get(user=request.user)
    if profile.role != "librarian":
        return redirect('dashboard')  # Only librarians can manage books

    books = Book.objects.all()
    return render(request, 'manage_books.html', {'books': books})


@login_required
def dashboard(request):
    profile = Profile.objects.get(user=request.user)  # Get user profile

    if profile.role == "librarian":
        return render(request, 'librarian_dashboard.html', {'user': request.user})
    else:
        return render(request, 'student_dashboard.html', {'user': request.user})

@login_required
def add_book(request):
    profile = Profile.objects.get(user=request.user)
    if profile.role != "librarian":
        return redirect('dashboard')  # Only librarians can add books

    if request.method == "POST":
        title = request.POST['title']
        author = request.POST['author']
        isbn = request.POST['isbn']
        total_stock = int(request.POST['total_stock'])

        Book.objects.create(
            title=title,
            author=author,
            isbn=isbn,
            total_stock=total_stock,
            available_stock=total_stock
        )
        return redirect('manage_books')

    return render(request, 'add_book.html')


@login_required
def librarian_dashboard(request):
    return render(request, 'librarian_dashboard.html')

@login_required
def student_dashboard(request):
    return render(request, 'student_dashboard.html')


def register(request):
    if request.method == "POST":
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        role = request.POST['role']  # Get role from form

        # Create user
        user = User.objects.create_user(username=username, email=email, password=password)
        Profile.objects.create(user=user, role=role)  # Assign role

        login(request, user)  
        return redirect('dashboard')  
    
    return render(request, 'register.html')


def home(request):
    return render(request, 'home.html')


def user_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
    
    return render(request, 'login.html')

def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def manage_requests(request):
    profile = Profile.objects.get(user=request.user)
    if profile.role != "librarian":
        return redirect('dashboard')  # Only librarians can manage requests

    requests = BookRequest.objects.filter(status='pending')
    return render(request, 'manage_requests.html', {'requests': requests})

@login_required
def approve_request(request, request_id):
    book_request = BookRequest.objects.get(id=request_id)
    book = book_request.book

    if book.available_stock > 0:
        book_request.status = 'approved'
        book_request.save()
        book.available_stock -= 1
        book.save()

    return redirect('manage_requests')

@login_required
def reject_request(request, request_id):
    book_request = BookRequest.objects.get(id=request_id)
    book_request.status = 'rejected'
    book_request.save()
    
    return redirect('manage_requests')

@login_required
def issue_book(request, request_id):
    book_request = BookRequest.objects.get(id=request_id)

    if book_request.status == 'approved' and book_request.book.available_stock > 0:
        IssuedBook.objects.create(student=book_request.student, book=book_request.book)
        book_request.book.available_stock -= 1
        book_request.book.save()
        book_request.delete()  # Remove request after issuing

    return redirect('manage_requests')

@login_required
def my_issued_books(request):
    profile = Profile.objects.get(user=request.user)
    if profile.role != "student":
        return redirect('dashboard')

    issued_books = IssuedBook.objects.filter(student=request.user, status='issued')
    return render(request, 'my_issued_books.html', {'issued_books': issued_books})

@login_required
def issued_books_summary(request):
    profile = Profile.objects.get(user=request.user)
    if profile.role != "librarian":
        return redirect('dashboard')

    issued_books = IssuedBook.objects.filter(status='issued')
    return render(request, 'issued_books_summary.html', {'issued_books': issued_books})

@login_required
def mark_damaged(request, issued_id):
    issued_book = IssuedBook.objects.get(id=issued_id)
    issued_book.status = 'damaged'
    issued_book.book.available_stock -= 1  # Reduce available stock
    issued_book.book.save()
    issued_book.save()
    return redirect('issued_books_summary')


@login_required
def library_summary(request):
    total_books = Book.objects.count()
    total_issued = IssuedBook.objects.filter(status='issued').count()
    total_damaged = IssuedBook.objects.filter(status='damaged').count()
    available_stock = Book.objects.aggregate(total_stock=models.Sum('available_stock'))['total_stock'] or 0

    return render(request, 'library_summary.html', {
        'total_books': total_books,
        'total_issued': total_issued,
        'total_damaged': total_damaged,
        'available_stock': available_stock
    })
