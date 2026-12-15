from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
    View,
)

from notes.forms import NoteForm
from notes.models import Note


class NoteListView(LoginRequiredMixin, ListView):
    model = Note

    def get_queryset(self):
        return Note.objects.for_user(self.request.user)  # type: ignore


class NoteCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Note
    form_class = NoteForm
    success_url = reverse_lazy("note_list")
    success_message = "Nota criada com sucesso!"

    def form_valid(self, form):
        form.instance.user = self.request.user  # type: ignore
        return super().form_valid(form)


class NoteUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Note
    form_class = NoteForm
    success_url = reverse_lazy("note_list")
    success_message = "Nota atualizada com sucesso!"

    def get_queryset(self):
        return Note.objects.for_user(self.request.user)  # type: ignore


class NoteDeleteView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Note
    success_url = reverse_lazy("note_list")
    success_message = "Nota excluída com sucesso!"

    def get_queryset(self):
        return Note.objects.for_user(self.request.user)  # type: ignore


class NoteDetailView(LoginRequiredMixin, DetailView):
    model = Note

    def get_queryset(self):
        return Note.objects.for_user(self.request.user)  # type: ignore


class NoteBulkActionView(LoginRequiredMixin, View):
    """Handle bulk deletion of user-owned notes."""

    def post(self, request):
        valid_ids = [
            int(v)
            for v in request.POST.getlist("selected_ids")
            if v.isascii() and v.isdigit() and int(v) <= 9223372036854775807
        ]
        action = request.POST.get("action")

        if action != "delete" or not valid_ids:
            messages.warning(request, "Nenhuma nota válida foi selecionada.")
            return redirect("note_list")

        qs = Note.objects.for_user(request.user).filter(pk__in=valid_ids)
        if not qs.exists():
            messages.warning(request, "Nenhuma nota válida foi selecionada.")
            return redirect("note_list")

        qs.delete()
        messages.success(request, "Notas selecionadas excluídas com sucesso!")
        return redirect("note_list")