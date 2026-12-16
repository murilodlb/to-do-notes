from datetime import date

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView, View

from .forms import TodoForm
from .models import Todo


class TodoListView(LoginRequiredMixin, ListView):
    model = Todo
    def get_queryset(self):
        return Todo.objects.for_user(self.request.user) # type: ignore


class TodoCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Todo
    form_class = TodoForm
    success_url = reverse_lazy("todo_list")
    success_message = "Tarefa criada com sucesso!"

    def form_valid(self, form):
        form.instance.user = self.request.user # type: ignore
        return super().form_valid(form)


class TodoUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Todo
    form_class = TodoForm
    success_url = reverse_lazy("todo_list")
    success_message = "Tarefa atualizada com sucesso!"

    def get_queryset(self):
        return Todo.objects.for_user(self.request.user)  # type: ignore


class TodoDeleteView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Todo
    success_url = reverse_lazy("todo_list")
    success_message = "Tarefa excluída com sucesso!"

    def get_queryset(self):
        return Todo.objects.for_user(self.request.user)  # type: ignore


class TodoCompleteView(LoginRequiredMixin, View):
    def get(self, request, pk):
        todo = get_object_or_404(Todo.objects.for_user(request.user), pk=pk)
        todo.mark_as_finished()
        return redirect("todo_list")


class TodoBulkActionView(LoginRequiredMixin, View):
    def post(self, request):
        valid_ids = [
            int(v)
            for v in request.POST.getlist("selected_ids")
            if v.isascii() and v.isdigit() and int(v) <= 9223372036854775807
        ]
        action = request.POST.get("action")

        if not valid_ids or action not in {"complete", "delete"}:
            messages.warning(request, "Nenhuma tarefa válida foi selecionada.")
            return redirect("todo_list")

        qs = Todo.objects.for_user(request.user).filter(pk__in=valid_ids)
        if not qs.exists():
            messages.warning(request, "Nenhuma tarefa válida foi selecionada.")
            return redirect("todo_list")

        if action == "complete":
            updated_count = qs.filter(finished_at__isnull=True).update(finished_at=date.today())
            if updated_count == 0:
                messages.info(request, "As tarefas selecionadas já estavam concluídas.")
            else:
                messages.success(request, "Tarefas selecionadas concluídas com sucesso!")
        elif action == "delete":
            qs.delete()
            messages.success(request, "Tarefas selecionadas excluídas com sucesso!")

        return redirect("todo_list")
