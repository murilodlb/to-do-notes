from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import Note


class NoteDuplicateSubmitTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(username="noteuser", password="securepassword123")
        self.client.force_login(self.user)
        self.create_url = reverse("note_create")

    def test_rapid_identical_post_creates_only_one_note(self):
        payload = {"title": "Minha Nota", "body": "Conteúdo da nota"}
        resp1 = self.client.post(self.create_url, payload)
        resp2 = self.client.post(self.create_url, payload)

        self.assertEqual(resp1.status_code, 302)
        self.assertEqual(resp2.status_code, 302)
        self.assertEqual(Note.objects.filter(user=self.user).count(), 1)

    def test_distinct_post_payloads_both_succeed(self):
        resp1 = self.client.post(self.create_url, {"title": "Nota 1", "body": "Texto 1"})
        resp2 = self.client.post(self.create_url, {"title": "Nota 2", "body": "Texto 2"})

        self.assertEqual(resp1.status_code, 302)
        self.assertEqual(resp2.status_code, 302)
        self.assertEqual(Note.objects.filter(user=self.user).count(), 2)

    def test_invalid_post_does_not_lock_subsequent_submission(self):
        invalid_payload = {"title": "", "body": "Sem título"}
        resp1 = self.client.post(self.create_url, invalid_payload)
        resp2 = self.client.post(self.create_url, invalid_payload)

        self.assertEqual(resp1.status_code, 200)
        self.assertEqual(resp2.status_code, 200)


class NoteFormBulkAndUITests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(username="author1", password="securepassword123")
        self.other_user = User.objects.create_user(username="author2", password="securepassword123")
        self.client.force_login(self.user)

    def test_note_form_renders_enlarged_conteudo_textarea(self):
        resp = self.client.get(reverse("note_create"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'rows="16"')
        self.assertContains(resp, "min-height: 360px")

    def test_bulk_delete_removes_only_selected_user_notes(self):
        n1 = Note.objects.create(title="Apagar", body="Texto", user=self.user)
        n2 = Note.objects.create(title="Manter", body="Texto", user=self.user)
        other_note = Note.objects.create(title="Alheia", body="Texto", user=self.other_user)

        resp = self.client.post(
            reverse("note_bulk_action"),
            {"action": "delete", "selected_ids": [str(n1.pk), str(other_note.pk)]},
        )
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Note.objects.filter(pk=n1.pk).exists())
        self.assertTrue(Note.objects.filter(pk=n2.pk).exists())
        self.assertTrue(Note.objects.filter(pk=other_note.pk).exists())

    def test_bulk_delete_with_invalid_ids_redirects_safely(self):
        Note.objects.create(title="Segura", body="Texto", user=self.user)
        resp = self.client.post(
            reverse("note_bulk_action"),
            {"action": "delete", "selected_ids": ["invalid", "", "١", "9223372036854775808"]},
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Note.objects.filter(user=self.user).count(), 1)

    def test_bulk_action_with_invalid_action_or_unauthenticated_is_safe(self):
        note = Note.objects.create(title="Protegida", body="Texto", user=self.user)
        resp_invalid = self.client.post(
            reverse("note_bulk_action"),
            {"action": "archive", "selected_ids": [str(note.pk)]},
        )
        self.assertEqual(resp_invalid.status_code, 302)
        self.assertTrue(Note.objects.filter(pk=note.pk).exists())

        self.client.logout()
        resp_anon = self.client.post(
            reverse("note_bulk_action"),
            {"action": "delete", "selected_ids": [str(note.pk)]},
        )
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn(reverse("login"), resp_anon.url)
        self.assertTrue(Note.objects.filter(pk=note.pk).exists())

    def test_note_detail_update_and_delete_prevent_cross_user_access(self):
        other_note = Note.objects.create(title="Privada", body="Segredo", user=self.other_user)
        self.assertEqual(self.client.get(reverse("note_detail", args=[other_note.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("note_update", args=[other_note.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("note_delete", args=[other_note.pk])).status_code, 404)

    def test_note_list_renders_hover_icon_actions_with_spans_and_checkboxes(self):
        note = Note.objects.create(title="Ideia", body="Corpo da nota", user=self.user)
        resp = self.client.get(reverse("note_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "hover-actions")
        self.assertContains(resp, '<span class="icon-label">Ver detalhes</span>', html=True)
        self.assertContains(resp, '<span class="icon-label">Editar</span>', html=True)
        self.assertContains(resp, '<span class="icon-label">Excluir</span>', html=True)
        self.assertContains(resp, f'value="{note.pk}"')
        self.assertContains(resp, '<span class="visually-hidden">Fechar</span>', html=True)
        self.assertNotContains(resp, "btn-danger btn-sm")

    def test_note_detail_renders_clean_toolbar_with_spans(self):
        note = Note.objects.create(title="Detalhe", body="Conteúdo detalhado", user=self.user)
        resp = self.client.get(reverse("note_detail", args=[note.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "<span>Voltar</span>", html=True)
        self.assertContains(resp, "<span>Editar</span>", html=True)
        self.assertContains(resp, "<span>Excluir</span>", html=True)
        self.assertNotContains(resp, '<a href="/notes/" class="btn btn-secondary">', html=False)
