from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from feedback.models import Feedback

User = get_user_model()


class AnalysisSummaryTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="regularuser",
            email="regular@example.com",
            password="StrongPass123",
        )
        self.admin = User.objects.create_superuser(
            username="adminuser",
            email="admin@example.com",
            password="AdminPass123",
            role="admin",
        )
        self.url = "/api/summary/"

    def authenticate(self, username, password):
        response = self.client.post(
            "/api/users/login/",
            {"username": username, "password": password},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        token = response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    # Verifies a regular authenticated user cannot access the admin summary endpoint.
    def test_non_admin_cannot_access_summary(self):
        self.authenticate("regularuser", "StrongPass123")

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    # Verifies an unauthenticated request to the summary endpoint is rejected.
    def test_unauthenticated_cannot_access_summary(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # Verifies an admin user can access the analysis summary endpoint.
    def test_admin_can_access_summary(self):
        self.authenticate("adminuser", "AdminPass123")

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # Verifies the summary response contains the expected top-level and nested keys.
    def test_summary_response_has_correct_structure(self):
        self.authenticate("adminuser", "AdminPass123")

        response = self.client.get(self.url)

        self.assertIn("sentiment_distribution", response.data)
        self.assertIn("monthly_trends", response.data)
        self.assertIn("labels", response.data["sentiment_distribution"])
        self.assertIn("data", response.data["sentiment_distribution"])
        self.assertIn("labels", response.data["monthly_trends"])
        self.assertIn("data", response.data["monthly_trends"])

    # Verifies sentiment distribution aggregates the correct counts for stored feedback.
    def test_sentiment_distribution_counts_correctly(self):
        Feedback.objects.create(
            user=self.user,
            message="Great service.",
            sentiment="Positive",
            polarity_score=0.8,
        )
        Feedback.objects.create(
            user=self.user,
            message="Excellent support.",
            sentiment="Positive",
            polarity_score=0.9,
        )
        Feedback.objects.create(
            user=self.user,
            message="Very disappointing.",
            sentiment="Negative",
            polarity_score=-0.8,
        )
        self.authenticate("adminuser", "AdminPass123")

        response = self.client.get(self.url)

        distribution = dict(
            zip(
                response.data["sentiment_distribution"]["labels"],
                response.data["sentiment_distribution"]["data"],
            )
        )
        self.assertEqual(distribution["Positive"], 2)
        self.assertEqual(distribution["Negative"], 1)
