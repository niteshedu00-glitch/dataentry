from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Record

User = get_user_model()

class RecordTests(TestCase):
    def setUp(self):
        self.a = User.objects.create_user("alice", password="pass12345!x")
        self.b = User.objects.create_user("bob", password="pass12345!x")
        self.rec = Record.objects.create(owner=self.a, title="Alice item", amount=10)

    def test_login_required(self):
        r = self.client.get(reverse("dashboard"))
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login/", r["Location"])

    def test_dashboard_and_create(self):
        self.client.login(username="alice", password="pass12345!x")
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)
        r = self.client.post(reverse("record_create"), {
            "title": "New", "amount": "5.50", "status": "active", "date": "2026-01-05", "description": ""})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Record.objects.filter(owner=self.a).count(), 2)

    def test_users_cannot_access_others_data(self):
        self.client.login(username="bob", password="pass12345!x")
        self.assertEqual(self.client.get(reverse("record_detail", args=[self.rec.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("record_delete", args=[self.rec.pk])).status_code, 404)
        self.assertTrue(Record.objects.filter(pk=self.rec.pk).exists())

    def test_csv_export(self):
        self.client.login(username="alice", password="pass12345!x")
        r = self.client.get(reverse("record_export"))
        self.assertEqual(r["Content-Type"], "text/csv")
        self.assertIn("Alice item", r.content.decode())
