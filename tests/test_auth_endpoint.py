import base64
import contextlib
import io
import json
import unittest
from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import Mock, patch

from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from starlette.requests import Request
from clerk_backend_api.security.types import TokenVerificationErrorReason

from app.auth import (
    _decode_unverified_payload,
    require_auth,
    require_registered_user,
)
from app.api.auth_routes import register_clerk_user


class RegisterClerkUserEndpointTests(unittest.TestCase):
    def test_returns_verified_claims_without_returning_the_token(self) -> None:
        claims = {"sub": "user_test", "sid": "sess_test"}
        state = SimpleNamespace(payload=claims, token="private-session-token")
        user = SimpleNamespace(
            id="user-row-id",
            clerk_id="user_test",
            email="test@example.com",
            first_name="Test",
            last_name="User",
        )
        db = Mock()
        db.scalar.return_value = user

        printed_output = io.StringIO()
        with contextlib.redirect_stdout(printed_output):
            result = register_clerk_user(state, db)

        self.assertEqual(result["authenticated"], True)
        self.assertEqual(result["claims"], claims)
        self.assertTrue(result["registered"])
        self.assertEqual(result["user"]["clerk_id"], "user_test")
        self.assertNotIn("token", result)
        self.assertEqual(json.loads(printed_output.getvalue()), claims)
        db.commit.assert_not_called()

    def test_registers_a_first_time_clerk_user(self) -> None:
        profile = SimpleNamespace(
            email_addresses=[
                SimpleNamespace(id="email_primary", email_address="test@example.com")
            ],
            primary_email_address_id="email_primary",
            first_name="Test",
            last_name="User",
        )
        clerk_client = Mock()
        clerk_client.users.get.return_value = profile
        db = Mock()
        db.scalar.return_value = None

        def add_user(user) -> None:
            user.id = uuid4()

        db.add.side_effect = add_user
        with (
            patch("app.api.auth_routes.settings") as fake_settings,
            patch(
                "app.api.auth_routes.Clerk",
                return_value=clerk_client,
            ) as clerk_factory,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            fake_settings.CLERK_SECRET_KEY = "test-secret"
            result = register_clerk_user(
                SimpleNamespace(payload={"sub": "clerk_user"}),
                db,
            )

        clerk_factory.assert_called_once_with(bearer_auth="test-secret")
        clerk_client.users.get.assert_called_once_with(user_id="clerk_user")
        saved_user = db.add.call_args.args[0]
        self.assertEqual(saved_user.clerk_id, "clerk_user")
        self.assertEqual(saved_user.email, "test@example.com")
        self.assertEqual(saved_user.first_name, "Test")
        self.assertEqual(saved_user.last_name, "User")
        db.commit.assert_called_once()
        self.assertTrue(result["registered"])

    def test_rejects_a_verified_clerk_user_without_a_local_registration(self) -> None:
        db = Mock()
        db.scalar.return_value = None

        with self.assertRaises(HTTPException) as error:
            require_registered_user(
                SimpleNamespace(payload={"sub": "clerk_user"}),
                db,
            )

        self.assertEqual(error.exception.status_code, 403)

    def test_rejects_verified_state_without_claims(self) -> None:
        with self.assertRaises(HTTPException) as error:
            register_clerk_user(SimpleNamespace(payload=None))

        self.assertEqual(error.exception.status_code, 500)

    def test_decodes_claims_before_rejecting_an_unverified_bearer_token(self) -> None:
        claims = {"sub": "user_unverified", "role": "guest"}
        payload = base64.urlsafe_b64encode(
            json.dumps(claims).encode("utf-8")
        ).decode("ascii").rstrip("=")
        token = f"header.{payload}.invalid-signature"
        request = Request(
            {
                "type": "http",
                "method": "GET",
                "path": "/auth/register",
                "headers": [
                    (b"authorization", f"Bearer {token}".encode("ascii"))
                ],
                "query_string": b"",
            }
        )
        fake_settings = SimpleNamespace(
            CLERK_SECRET_KEY="test-secret",
            CLERK_JWT_KEY=None,
            CLERK_AUTHORIZED_PARTIES="https://frontend.example",
        )
        fake_state = SimpleNamespace(
            is_signed_in=False,
            reason=None,
            message=None,
        )
        printed_output = io.StringIO()

        with (
            patch("app.auth.settings", fake_settings),
            patch("app.auth.authenticate_request", return_value=fake_state),
            contextlib.redirect_stdout(printed_output),
            self.assertRaises(HTTPException) as error,
        ):
            require_auth(
                request,
                HTTPAuthorizationCredentials(
                    scheme="Bearer",
                    credentials=token,
                ),
            )

        self.assertEqual(error.exception.status_code, 401)
        self.assertEqual(
            error.exception.detail,
            {
                "code": "unauthorized",
                "message": "Clerk could not verify the supplied session token.",
            },
        )
        output = printed_output.getvalue()
        decoder = json.JSONDecoder()
        pending_output, offset = decoder.raw_decode(output)
        failure_output, _ = decoder.raw_decode(output[offset:].lstrip())
        self.assertEqual(
            pending_output,
            {
                "verification": "pending",
                "decoded_claims_unverified": claims,
                "decode_error": None,
            },
        )
        self.assertEqual(
            failure_output,
            {
                "verification": "failed",
                "reason": {
                    "code": "unauthorized",
                    "message": "Clerk could not verify the supplied session token.",
                },
            },
        )
        self.assertEqual(_decode_unverified_payload(token), (claims, None))

    def test_accepts_verified_session_without_checking_azp(self) -> None:
        request = Request(
            {
                "type": "http",
                "method": "GET",
                "path": "/auth/register",
                "headers": [],
                "query_string": b"",
            }
        )
        state = SimpleNamespace(
            is_signed_in=True,
            payload={"sub": "clerk_user", "azp": "https://other.example"},
        )
        fake_settings = SimpleNamespace(
            CLERK_SECRET_KEY="test-secret",
            CLERK_JWT_KEY=None,
        )

        with (
            patch("app.auth.settings", fake_settings),
            patch("app.auth.authenticate_request", return_value=state) as authenticate,
        ):
            result = require_auth(request)

        self.assertIs(result, state)
        authenticate.assert_called_once()

    def test_returns_clerk_reason_message_for_expired_token(self) -> None:
        reason = TokenVerificationErrorReason.TOKEN_EXPIRED
        fake_state = SimpleNamespace(
            is_signed_in=False,
            reason=reason,
            message=reason.value[1],
        )
        request = Request(
            {
                "type": "http",
                "method": "GET",
                "path": "/auth/register",
                "headers": [],
                "query_string": b"",
            }
        )
        fake_settings = SimpleNamespace(
            CLERK_SECRET_KEY="test-secret",
            CLERK_JWT_KEY=None,
            CLERK_AUTHORIZED_PARTIES="https://frontend.example",
        )

        with (
            patch("app.auth.settings", fake_settings),
            patch("app.auth.authenticate_request", return_value=fake_state),
            self.assertRaises(HTTPException) as error,
        ):
            require_auth(request)

        self.assertEqual(
            error.exception.detail,
            {
                "code": "token-expired",
                "message": "Token has expired and is no longer valid.",
            },
        )


if __name__ == "__main__":
    unittest.main()
