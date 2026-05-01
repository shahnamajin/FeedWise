from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from feedback.models import Feedback

User = get_user_model()


class FeedbackModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="modeluser",
            email="model@example.com",
            password="StrongPass123",
        )

    # Verifies a Feedback instance saves all model fields correctly.
    def test_feedback_model_creation(self):
        feedback = Feedback.objects.create(
            user=self.user,
            message="This product is very helpful.",
            sentiment="Positive",
            polarity_score=0.88,
        )

        self.assertEqual(feedback.user, self.user)
        self.assertEqual(feedback.message, "This product is very helpful.")
        self.assertEqual(feedback.sentiment, "Positive")
        self.assertEqual(feedback.polarity_score, 0.88)
        self.assertIsNotNone(feedback.timestamp)

    # Verifies the string representation matches the model's current string format.
    def test_feedback_str_method(self):
        feedback = Feedback.objects.create(
            user=self.user,
            message="Nice work.",
            sentiment="Positive",
            polarity_score=0.7,
        )

        self.assertEqual(str(feedback), f"Feedback {feedback.id} - Positive")


class SentimentAnalysisTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/api/feedback/"

    # Verifies clearly positive text is classified as Positive.
    def test_positive_sentiment(self):
        response = self.client.post(
            self.url,
            {"message": "This product is amazing and I love it!"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["sentiment"], "Positive")

    # Verifies clearly negative text is classified as Negative.
    def test_negative_sentiment(self):
        response = self.client.post(
            self.url,
            {"message": "This is terrible, worst experience ever!"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["sentiment"], "Negative")

    # Verifies neutral text is classified as Neutral.
    def test_neutral_sentiment(self):
        response = self.client.post(
            self.url,
            {"message": "The product arrived on Tuesday."},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["sentiment"], "Neutral")

    # Verifies the computed polarity score is persisted as a float value.
    def test_polarity_score_saved(self):
        response = self.client.post(
            self.url,
            {"message": "I really enjoyed using this service."},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        feedback = Feedback.objects.get(pk=response.data["id"])
        self.assertIsInstance(feedback.polarity_score, float)
        self.assertEqual(feedback.polarity_score, response.data["polarity_score"])

    # Verifies blank feedback is rejected before sentiment analysis runs.
    def test_feedback_message_cannot_be_blank(self):
        response = self.client.post(
            self.url,
            {"message": "    "},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("message", response.data)

    # Verifies very short feedback is rejected by serializer validation.
    def test_feedback_message_must_be_long_enough(self):
        response = self.client.post(
            self.url,
            {"message": "bad"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("message", response.data)


class FeedbackAPIPermissionTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(
            username="user1",
            email="user1@example.com",
            password="StrongPass123",
        )
        self.user2 = User.objects.create_user(
            username="user2",
            email="user2@example.com",
            password="StrongPass123",
        )
        self.admin = User.objects.create_superuser(
            username="adminuser",
            email="admin@example.com",
            password="AdminPass123",
            role="admin",
        )

    def authenticate(self, username, password):
        response = self.client.post(
            "/api/users/login/",
            {"username": username, "password": password},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        token = response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    # Verifies anonymous users can submit feedback successfully.
    def test_anonymous_can_submit_feedback(self):
        response = self.client.post(
            "/api/feedback/",
            {"message": "Anonymous feedback submission."},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    # Verifies anonymous users cannot access the authenticated user's feedback list.
    def test_anonymous_cannot_access_user_feedback(self):
        response = self.client.get("/api/feedback/user/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # Verifies an authenticated user only receives their own feedback entries.
    def test_authenticated_user_sees_only_own_feedback(self):
        Feedback.objects.create(
            user=self.user1,
            message="Feedback from user one.",
            sentiment="Positive",
            polarity_score=0.6,
        )
        Feedback.objects.create(
            user=self.user2,
            message="Feedback from user two.",
            sentiment="Negative",
            polarity_score=-0.7,
        )

        self.authenticate("user1", "StrongPass123")
        response = self.client.get("/api/feedback/user/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["username"], "user1")
        self.assertEqual(response.data[0]["message"], "Feedback from user one.")

    # Verifies a regular user cannot delete feedback through the admin-only endpoint.
    def test_non_admin_cannot_delete_feedback(self):
        feedback = Feedback.objects.create(
            user=self.user1,
            message="Cannot delete this.",
            sentiment="Neutral",
            polarity_score=0.0,
        )

        self.authenticate("user1", "StrongPass123")
        response = self.client.delete(f"/api/feedback/{feedback.id}/")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Feedback.objects.filter(pk=feedback.id).exists())

    # Verifies an admin user can delete feedback successfully.
    def test_admin_can_delete_feedback(self):
        feedback = Feedback.objects.create(
            user=self.user1,
            message="Admin can delete this.",
            sentiment="Neutral",
            polarity_score=0.0,
        )

        self.authenticate("adminuser", "AdminPass123")
        response = self.client.delete(f"/api/feedback/{feedback.id}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Feedback.objects.filter(pk=feedback.id).exists())
