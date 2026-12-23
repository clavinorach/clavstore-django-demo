from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from .token import user_tokenizer_generate


class AccountDemoTests(TestCase):
    def test_register_and_verify_without_external_email_service(self):
        response = self.client.post(reverse("register"), {
            "username": "example-learner", "email": "learner@example.com",
            "password1": "Synthetic-Demo-Pass-51!", "password2": "Synthetic-Demo-Pass-51!"
        })
        self.assertRedirects(response, reverse("email-verification-sent"))
        user = User.objects.get(username="example-learner")
        self.assertFalse(user.is_active)
        self.assertEqual(len(mail.outbox), 1)
        verify = reverse("email-verification", args=[
            urlsafe_base64_encode(force_bytes(user.pk)), user_tokenizer_generate.make_token(user)])
        self.assertRedirects(self.client.get(verify), reverse("email-verification-success"))
        user.refresh_from_db()
        self.assertTrue(user.is_active)
        self.assertRedirects(self.client.get(verify), reverse("email-verification-failed"))

    def test_invalid_verification_and_logout_method(self):
        self.assertRedirects(self.client.get(reverse("email-verification", args=["invalid", "invalid"])),
                             reverse("email-verification-failed"))
        user = User.objects.create_user("demo-user", password="synthetic-test-pass")
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("user-logout")).status_code, 405)
        self.assertRedirects(self.client.post(reverse("user-logout")), reverse("store"))
        self.assertNotIn("_auth_user_id", self.client.session)
