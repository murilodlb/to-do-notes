from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import TemplateView

from notes.views import (
    NoteBulkActionView,
    NoteCreateView,
    NoteDeleteView,
    NoteDetailView,
    NoteListView,
    NoteUpdateView,
)
from todos.views import (
    TodoBulkActionView,
    TodoCompleteView,
    TodoCreateView,
    TodoDeleteView,
    TodoListView,
    TodoUpdateView,
)

from .views import CustomLoginView, SignUpView

urlpatterns = [
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    path('admin/', admin.site.urls),

    path("todos/", TodoListView.as_view(), name="todo_list"),
    path("todos/create", TodoCreateView.as_view(), name="todo_create"),
    path("todos/update/<int:pk>", TodoUpdateView.as_view(), name="todo_update"),
    path("todos/delete/<int:pk>", TodoDeleteView.as_view(), name="todo_delete"),
    path("todos/complete/<int:pk>", TodoCompleteView.as_view(), name="todo_complete"),
    path("todos/bulk", TodoBulkActionView.as_view(), name="todo_bulk_action"),

    path("notes/", NoteListView.as_view(), name="note_list"),
    path("notes/create", NoteCreateView.as_view(), name="note_create"),
    path("notes/update/<int:pk>", NoteUpdateView.as_view(), name="note_update"),
    path("notes/delete/<int:pk>", NoteDeleteView.as_view(), name="note_delete"),
    path("notes/bulk", NoteBulkActionView.as_view(), name="note_bulk_action"),
    path('notes/<int:pk>/', NoteDetailView.as_view(), name='note_detail'),

    path('login', CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('signup', SignUpView.as_view(), name='signup'),

    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='password_reset_form.html'), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'), name='password_reset_complete'),
]
