import base64
import contextlib
import io
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from starlette.requests import Request
from clerk_backend_api.security.types import TokenVerificationErrorReason

from app.auth import _decode_unverified_payload, require_auth
from app.api.auth_routes import verify_clerk_session


class VerifyClerkSessionEndpointTests(unittest.TestCase):
    def test_returns_verified_claims_without_returning_the_token(self) -> None:
        claims = {"sub": "user_test", "sid": "sess_test"}
        state = SimpleNamespace(payload=claims, token="private-session-token")

        printed_output = io.StringIO()
        with contextlib.redirect_stdout(printed_output):
            result = verify_clerk_session(state)

        self.assertEqual(result, {"authenticated": True, "claims": claims})
        self.assertNotIn("token", result)
        self.assertEqual(json.loads(printed_output.getvalue()), claims)

    def test_rejects_verified_state_without_claims(self) -> None:
        with self.assertRaises(HTTPException) as error:
            verify_clerk_session(SimpleNamespace(payload=None))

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
                "path": "/auth/verify",
                "headers": [
                    (b"authorization", f"Bearer {token}".encode("ascii"))
                ],
                "query_string": b"",
            }
        )
        fake_settings = SimpleNamespace(
            CLERK_SECRET_KEY="test-secret",
            CLERK_JWT_KEY=None,
            CLERK_AUTHORIZED_PARTIES="",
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
                "path": "/auth/verify",
                "headers": [],
                "query_string": b"",
            }
        )
        fake_settings = SimpleNamespace(
            CLERK_SECRET_KEY="test-secret",
            CLERK_JWT_KEY=None,
            CLERK_AUTHORIZED_PARTIES="",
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
