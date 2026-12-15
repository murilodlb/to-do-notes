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

    def test_base_template_has_single_main_landmark_and_ui_controllers(self):
        response = self.client.get(self.signup_url)
        self.assertEqual(response.status_code, 200)
        html = response.content.decode("utf-8")
        self.assertEqual(html.count("<main"), 1)
        self.assertIn("page-card", html)
        self.assertIn("hover-reveal-item", html)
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
