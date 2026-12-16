from django.contrib.auth.models import User
from django.contrib.messages import get_messages
from django.test import Client, TestCase
from django.urls import reverse

from .forms import SignUpForm


class SignUpViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.signup_url = reverse("signup")

    def test_signup_form_valid(self):
        form = SignUpForm(data={
            "username": "newuser",
            "email": "newuser@example.com",
            "password1": "ComplexPass123!@",
            "password2": "ComplexPass123!@",
        })
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(user.username, "newuser")
        self.assertEqual(user.email, "newuser@example.com")

    def test_signup_form_requires_email(self):
        form = SignUpForm(data={
            "username": "newuser",
            "email": "",
            "password1": "ComplexPass123!@",
            "password2": "ComplexPass123!@",
        })
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_signup_invalid_password_creates_single_consolidated_message(self):
        # Submitting simple short password triggering multiple password validators
        response = self.client.post(self.signup_url, {
            "username": "testuser1",
            "email": "test@example.com",
            "password1": "123",
            "password2": "123",
        })
        self.assertEqual(response.status_code, 200)

        # Retrieve messages stored in request
        messages = list(get_messages(response.wsgi_request))
        # Should be exactly 1 consolidated alert message
        self.assertEqual(len(messages), 1)
        alert_content = str(messages[0])
        self.assertIn("Erros no cadastro:", alert_content)

        # Fields username and email should be preserved in response HTML
        self.assertContains(response, 'value="testuser1"')
        self.assertContains(response, 'value="test@example.com"')

    def test_base_template_includes_double_submit_guard_script(self):
        response = self.client.get(self.signup_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-submitting")
        self.assertContains(response, "spinner-border")
        self.assertContains(response, "data-submitter-mirror")
        html = response.content.decode("utf-8")
        submit_idx = html.index("document.addEventListener('submit'")
        pageshow_idx = html.index("window.addEventListener('pageshow'")
        self.assertIn("data-submitter-mirror", html[submit_idx:pageshow_idx])
        self.assertIn("data-submitter-mirror", html[pageshow_idx:])

    def test_base_template_has_single_main_landmark_and_ui_controllers(self):
        response = self.client.get(self.signup_url)
        self.assertEqual(response.status_code, 200)
        html = response.content.decode("utf-8")
        self.assertEqual(html.count("<main"), 1)
        self.assertIn("page-card", html)
        self.assertIn("hover-reveal-item", html)
        self.assertIn(".table > tbody > tr.hover-reveal-item.is-selected > *", html)
        self.assertIn("--bs-table-accent-bg: rgba(var(--bs-primary-rgb), 0.08);", html)
        self.assertIn("hover-actions", html)
        self.assertIn("btn-icon", html)
        self.assertIn("btn-icon-success", html)
        self.assertIn("btn-icon-danger", html)
        self.assertIn("bulk-toolbar", html)
        self.assertIn("data-bulk-container", html)
        self.assertIn("data-select-all", html)
        self.assertIn("data-bulk-checkbox", html)
        self.assertIn("data-bulk-toolbar", html)
        self.assertIn("data-bulk-count", html)
        self.assertIn("data-bulk-clear", html)
        self.assertIn("icon-label", html)
        self.assertIn("<span>Claro</span>", html)
        self.assertIn("<span>Escuro</span>", html)
        self.assertIn("<span>Automático</span>", html)
        self.assertIn("<span>Entrar</span>", html)
        self.assertIn('<span class="visually-hidden">Alternar navegação</span>', html)
        self.assertIn("#bd-theme .icon-label", html)
        self.assertIn("#bd-theme:hover .icon-label", html)
        theme_btn_start = html.index('id="bd-theme"')
        theme_btn_end = html.index("</button>", theme_btn_start)
        theme_btn_html = html[theme_btn_start:theme_btn_end]
        self.assertIn("icon-label", theme_btn_html)
        self.assertIn('id="bd-theme-text"', theme_btn_html)
        self.assertIn("Alternar tema", theme_btn_html)
        self.assertNotIn("d-lg-none", theme_btn_html)
        self.assertNotIn("d-none", theme_btn_html)

    def test_base_template_authenticated_and_alert_button_spans(self):
        user = User.objects.create_user(username="navuser", password="ComplexPass123!@")
        self.client.force_login(user)
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode("utf-8")
        self.assertIn("<span>Sair</span>", html)

        self.client.logout()
        error_response = self.client.post(self.signup_url, {
            "username": "testuser1",
            "email": "test@example.com",
            "password1": "123",
            "password2": "123",
        })
        self.assertEqual(error_response.status_code, 200)
        self.assertContains(error_response, '<span class="visually-hidden">Fechar alerta</span>')


class ScreenAppearanceAndAccessibilityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="uiuser", password="securepassword123")
        self.client.force_login(self.user)

    def test_every_button_across_screens_has_descriptive_span_and_clean_layout(self):
        from html.parser import HTMLParser
        from notes.models import Note
        from todos.models import Todo

        todo = Todo.objects.create(title="Tarefa UI", user=self.user)
        note = Note.objects.create(title="Nota UI", body="Conteúdo UI", user=self.user)

        class ButtonSpanChecker(HTMLParser):
            def __init__(self):
                super().__init__()
                self.in_button = False
                self.button_depth = 0
                self.has_span = False
                self.current_attrs = {}
                self.failures = []

            def handle_starttag(self, tag, attrs):
                attr_dict = dict(attrs)
                classes = attr_dict.get("class", "").split()
                is_btn = tag == "button" or (tag == "a" and ("btn" in classes or "btn-icon" in classes))
                if is_btn and not self.in_button:
                    self.in_button = True
                    self.button_depth = 1
                    self.has_span = False
                    self.current_attrs = attr_dict
                elif self.in_button:
                    self.button_depth += 1
                    if tag == "span":
                        self.has_span = True

            def handle_endtag(self, tag):
                if self.in_button:
                    self.button_depth -= 1
                    if self.button_depth == 0:
                        if not self.has_span:
                            self.failures.append(self.current_attrs)
                        self.in_button = False

        urls = [
            reverse("home"),
            reverse("todo_list"),
            reverse("todo_create"),
            reverse("todo_update", args=[todo.pk]),
            reverse("todo_delete", args=[todo.pk]),
            reverse("note_list"),
            reverse("note_create"),
            reverse("note_update", args=[note.pk]),
            reverse("note_detail", args=[note.pk]),
            reverse("note_delete", args=[note.pk]),
            reverse("login"),
            reverse("signup"),
            reverse("password_reset"),
            reverse("password_reset_done"),
            reverse("password_reset_complete"),
        ]

        for url in urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Failed GET {url}")
            checker = ButtonSpanChecker()
            checker.feed(resp.content.decode("utf-8"))
            self.assertEqual(checker.failures, [], f"Buttons missing <span> on {url}: {checker.failures}")

        self.assertContains(self.client.get(reverse("todo_create")), "page-card")
        self.assertContains(self.client.get(reverse("note_create")), "page-card")
        self.assertContains(self.client.get(reverse("password_reset_done")), "page-card")

