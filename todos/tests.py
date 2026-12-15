from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase

from .forms import TodoForm
from .models import Todo


class TodoModelAndFormTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="securepassword123")

    def test_create_todo_with_deadline(self):
        tomorrow = date.today() + timedelta(days=1)
        todo = Todo.objects.create(
            title="Tarefa com prazo",
            deadline=tomorrow,
            user=self.user,
        )
        self.assertEqual(todo.deadline, tomorrow)
        self.assertEqual(str(todo), "Tarefa com prazo")

    def test_create_todo_without_deadline(self):
        todo = Todo.objects.create(
            title="Tarefa sem prazo",
            deadline=None,
            user=self.user,
        )
        self.assertIsNone(todo.deadline)
        self.assertEqual(str(todo), "Tarefa sem prazo")

    def test_todo_ordering_nulls_last(self):
        future_date = date.today() + timedelta(days=5)
        near_date = date.today() + timedelta(days=1)

        todo_null = Todo.objects.create(title="Sem prazo", deadline=None, user=self.user)
        todo_near = Todo.objects.create(title="Prazo perto", deadline=near_date, user=self.user)
        todo_future = Todo.objects.create(title="Prazo longe", deadline=future_date, user=self.user)

        ordered = list(Todo.objects.for_user(self.user))
        self.assertEqual(ordered[0], todo_near)
        self.assertEqual(ordered[1], todo_future)
        self.assertEqual(ordered[2], todo_null)

    def test_todo_form_has_date_widget(self):
        form = TodoForm()
        self.assertEqual(form.fields["deadline"].widget.input_type, "date")
        self.assertFalse(form.fields["deadline"].required)

    def test_todo_form_valid_without_deadline(self):
        form = TodoForm(data={"title": "Comprar pão", "deadline": ""})
        self.assertTrue(form.is_valid())
        todo = form.save(commit=False)
        self.assertIsNone(todo.deadline)

    def test_rapid_identical_post_creates_only_one_todo(self):
        from django.core.cache import cache
        from django.urls import reverse

        cache.clear()
        self.client.force_login(self.user)
        payload = {"title": "Tarefa única", "deadline": ""}
        url = reverse("todo_create")

        resp1 = self.client.post(url, payload)
        resp2 = self.client.post(url, payload)

        self.assertEqual(resp1.status_code, 302)
        self.assertEqual(resp2.status_code, 302)
        self.assertEqual(Todo.objects.filter(user=self.user, title="Tarefa única").count(), 1)

    def test_todo_list_complete_button_has_single_click_guard(self):
        from django.urls import reverse

        Todo.objects.create(title="Testar botão", user=self.user)
        self.client.force_login(self.user)
        response = self.client.get(reverse("todo_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-single-click="true"')


class TodoBulkAndUIRedesignTests(TestCase):
    def setUp(self):
        from django.core.cache import cache

        cache.clear()
        self.user = User.objects.create_user(username="todouser", password="securepassword123")
        self.other_user = User.objects.create_user(username="otheruser", password="securepassword123")
        self.client.force_login(self.user)

    def test_bulk_complete_marks_only_user_unfinished_todos(self):
        from django.urls import reverse

        past_date = date.today() - timedelta(days=3)
        t1 = Todo.objects.create(title="T1", user=self.user)
        t2 = Todo.objects.create(title="T2 já pronta", user=self.user, finished_at=past_date)
        other_todo = Todo.objects.create(title="De outro", user=self.other_user)

        resp = self.client.post(
            reverse("todo_bulk_action"),
            {"action": "complete", "selected_ids": [str(t1.pk), str(t2.pk), str(other_todo.pk)]},
        )
        self.assertEqual(resp.status_code, 302)
        t1.refresh_from_db()
        t2.refresh_from_db()
        other_todo.refresh_from_db()
        self.assertEqual(t1.finished_at, date.today())
        self.assertEqual(t2.finished_at, past_date)
        self.assertIsNone(other_todo.finished_at)

    def test_bulk_delete_removes_only_selected_user_todos(self):
        from django.urls import reverse

        t1 = Todo.objects.create(title="Apagar 1", user=self.user)
        t2 = Todo.objects.create(title="Manter 2", user=self.user)
        other_todo = Todo.objects.create(title="De outro", user=self.other_user)

        resp = self.client.post(
            reverse("todo_bulk_action"),
            {"action": "delete", "selected_ids": [str(t1.pk), str(other_todo.pk)]},
        )
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Todo.objects.filter(pk=t1.pk).exists())
        self.assertTrue(Todo.objects.filter(pk=t2.pk).exists())
        self.assertTrue(Todo.objects.filter(pk=other_todo.pk).exists())

    def test_bulk_action_with_empty_or_invalid_ids_redirects_safely(self):
        from django.urls import reverse

        Todo.objects.create(title="Intacta", user=self.user)
        resp = self.client.post(
            reverse("todo_bulk_action"),
            {"action": "delete", "selected_ids": ["abc", ""]},
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Todo.objects.filter(user=self.user).count(), 1)

    def test_single_todo_complete_and_delete_prevent_cross_user_access(self):
        from django.urls import reverse

        other_todo = Todo.objects.create(title="Secreta", user=self.other_user)
        resp_complete = self.client.get(reverse("todo_complete", args=[other_todo.pk]))
        resp_delete = self.client.post(reverse("todo_delete", args=[other_todo.pk]))
        resp_update = self.client.get(reverse("todo_update", args=[other_todo.pk]))
        self.assertEqual(resp_complete.status_code, 404)
        self.assertEqual(resp_delete.status_code, 404)
        self.assertEqual(resp_update.status_code, 404)
        other_todo.refresh_from_db()
        self.assertIsNone(other_todo.finished_at)

    def test_todo_list_renders_hover_icon_actions_with_spans_and_checkboxes(self):
        from django.urls import reverse

        todo = Todo.objects.create(title="Estudar Django", user=self.user)
        resp = self.client.get(reverse("todo_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "hover-actions")
        self.assertContains(resp, '<span class="icon-label">Concluir</span>', html=True)
        self.assertContains(resp, '<span class="icon-label">Editar</span>', html=True)
        self.assertContains(resp, '<span class="icon-label">Excluir</span>', html=True)
        self.assertContains(resp, f'value="{todo.pk}"')
        self.assertNotContains(resp, "btn-danger btn-sm")
        self.assertContains(resp, '<span class="visually-hidden">Fechar</span>', html=True)

    def test_bulk_action_with_invalid_action_does_not_modify_todos(self):
        from django.urls import reverse

        todo = Todo.objects.create(title="Intocada", user=self.user)
        resp = self.client.post(
            reverse("todo_bulk_action"),
            {"action": "invalid", "selected_ids": [str(todo.pk)]},
        )
        self.assertEqual(resp.status_code, 302)
        todo.refresh_from_db()
        self.assertIsNone(todo.finished_at)

    def test_unauthenticated_complete_and_bulk_action_redirect_to_login(self):
        from django.urls import reverse

        todo = Todo.objects.create(title="Protegida", user=self.user)
        self.client.logout()

        resp_complete = self.client.get(reverse("todo_complete", args=[todo.pk]))
        resp_bulk = self.client.post(
            reverse("todo_bulk_action"),
            {"action": "delete", "selected_ids": [str(todo.pk)]},
        )
        self.assertEqual(resp_complete.status_code, 302)
        self.assertIn(reverse("login"), resp_complete.url)
        self.assertEqual(resp_bulk.status_code, 302)
        self.assertIn(reverse("login"), resp_bulk.url)
        self.assertTrue(Todo.objects.filter(pk=todo.pk).exists())

    def test_bulk_complete_only_already_finished_todos_flashes_info_message(self):
        from django.contrib.messages import INFO, get_messages
        from django.urls import reverse

        past_date = date.today() - timedelta(days=5)
        t1 = Todo.objects.create(title="Já pronta 1", user=self.user, finished_at=past_date)
        t2 = Todo.objects.create(title="Já pronta 2", user=self.user, finished_at=past_date)

        resp = self.client.post(
            reverse("todo_bulk_action"),
            {"action": "complete", "selected_ids": [str(t1.pk), str(t2.pk)]},
        )
        self.assertEqual(resp.status_code, 302)
        t1.refresh_from_db()
        t2.refresh_from_db()
        self.assertEqual(t1.finished_at, past_date)
        self.assertEqual(t2.finished_at, past_date)

        msgs = list(get_messages(resp.wsgi_request))
        self.assertEqual(len(msgs), 1)
        self.assertEqual(msgs[0].level, INFO)
        self.assertEqual(str(msgs[0]), "As tarefas selecionadas já estavam concluídas.")

    def test_bulk_action_ignores_oversized_integer_ids(self):
        from django.contrib.messages import WARNING, get_messages
        from django.urls import reverse

        todo = Todo.objects.create(title="Normal", user=self.user)
        resp = self.client.post(
            reverse("todo_bulk_action"),
            {"action": "delete", "selected_ids": ["9223372036854775808", "99999999999999999999"]},
        )
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Todo.objects.filter(pk=todo.pk).exists())
        msgs = list(get_messages(resp.wsgi_request))
        self.assertEqual(len(msgs), 1)
        self.assertEqual(msgs[0].level, WARNING)
