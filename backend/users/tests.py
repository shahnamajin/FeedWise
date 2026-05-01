from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

User = get_user_model()


class UserRegistrationTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/api/users/register/"

    # Verifies a user can register successfully with valid input data.
    def test_user_can_register(self):
        response = self.client.post(
            self.url,
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "StrongPass123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    # Verifies registration fails when the username field is missing.
    def test_registration_requires_username(self):
        response = self.client.post(
            self.url,
            {
                "email": "nouser@example.com",
                "password": "StrongPass123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("username", response.data)

    # Verifies registration fails when the password field is missing.
    def test_registration_requires_password(self):
        response = self.client.post(
            self.url,
            {
                "username": "nopassword",
                "email": "nopassword@example.com",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    # Verifies newly registered users receive the default role of user.
    def test_default_role_is_user(self):
        response = self.client.post(
            self.url,
            {
                "username": "defaultrole",
                "email": "defaultrole@example.com",
                "password": "StrongPass123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="defaultrole")
        self.assertEqual(user.role, "user")

    # Verifies public registration cannot create admin users.
    def test_registration_cannot_assign_admin_role(self):
        response = self.client.post(
            self.url,
            {
                "username": "rolehacker",
                "email": "rolehacker@example.com",
                "password": "StrongPass123!",
                "role": "admin",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("role", response.data)

    # Verifies registration rejects passwords missing uppercase, lowercase, number, or special character requirements.
    def test_registration_requires_strong_password_pattern(self):
        response = self.client.post(
            self.url,
            {
                "username": "weakpassworduser",
                "email": "weakpassword@example.com",
                "password": "weakpass123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)


class JWTAuthTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="jwtuser",
            email="jwt@example.com",
            password="StrongPass123!",
        )

    def get_access_token(self, username="jwtuser", password="StrongPass123!"):
        response = self.client.post(
            "/api/users/login/",
            {"username": username, "password": password},
            format="json",
        )
        return response

    # Verifies a registered user can obtain JWT access and refresh tokens.
    def test_user_can_obtain_token(self):
        response = self.get_access_token()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    # Verifies invalid login credentials are rejected by the token endpoint.
    def test_invalid_credentials_rejected(self):
        response = self.client.post(
            "/api/users/login/",
            {"username": "jwtuser", "password": "WrongPass123!"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # Verifies blank usernames are rejected with a field-level validation error.
    def test_login_requires_username(self):
        response = self.client.post(
            "/api/users/login/",
            {"username": "   ", "password": "StrongPass123!"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("username", response.data)

    # Verifies an authenticated user can access their profile using a Bearer token.
    def test_authenticated_user_can_access_profile(self):
        token_response = self.get_access_token()
        access_token = token_response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        response = self.client.get("/api/users/me/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], "jwtuser")

    # Verifies profile access is denied when no token is provided.
    def test_unauthenticated_cannot_access_profile(self):
        response = self.client.get("/api/users/me/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
