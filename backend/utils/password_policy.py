"""Server-side password policy.

The frontend shows the same rules as a live checklist, but this module is the
source of truth: every path that sets a password (register, reset) must call
``enforce_password_policy``.
"""
import re

from fastapi import HTTPException, status

MIN_LENGTH = 8
# bcrypt only looks at the first 72 bytes; anything longer would be silently
# truncated, so reject it instead of pretending it adds security.
MAX_BYTES = 72

# Small deny-list of the most common passwords that still satisfy the
# character-class rules. Compared case-insensitively.
COMMON_PASSWORDS = {
    "password1", "password123", "passw0rd", "qwerty123", "welcome1",
    "welcome123", "admin123", "letmein1", "iloveyou1", "abcd1234",
    "aa123456", "changeme1", "monkey123", "dragon123", "football1",
    "baseball1", "sunshine1", "princess1", "chicken123", "poultry123",
    "poultryscan1", "test1234", "temp1234", "summer2024", "summer2025",
    "summer2026", "winter2025", "winter2026",
    "password1!", "password123!", "password@123", "p@ssw0rd", "p@ssword1",
    "p@ssw0rd1", "p@ssw0rd123", "passw0rd!", "qwerty123!", "qwerty@123",
    "welcome1!", "welcome123!", "welcome@123", "admin123!", "admin@123",
    "letmein1!", "iloveyou1!", "abc123!@#", "abcd1234!", "aa123456!",
    "1qaz@wsx", "1q2w3e4r!", "zaq12wsx!", "changeme1!", "summer2024!",
    "summer2025!", "summer2026!", "winter2025!", "winter2026!", "monkey123!",
    "dragon123!", "football1!", "baseball1!", "sunshine1!", "princess1!",
    "chicken123!", "poultry123!", "poultryscan1!", "test1234!", "temp1234!",
}


def password_policy_errors(
    password: str,
    *,
    email: str | None = None,
    fullname: str | None = None,
    username: str | None = None,
) -> list[str]:
    """Return a list of human-readable rule violations (empty list = OK)."""
    errors: list[str] = []
    password = password or ""

    if len(password) < MIN_LENGTH:
        errors.append(f"be at least {MIN_LENGTH} characters long")
    if len(password.encode("utf-8")) > MAX_BYTES:
        errors.append(f"be at most {MAX_BYTES} characters long")
    if not re.search(r"[a-z]", password):
        errors.append("include a lowercase letter")
    if not re.search(r"[A-Z]", password):
        errors.append("include an uppercase letter")
    if not re.search(r"\d", password):
        errors.append("include a number")
    if password != password.strip():
        errors.append("not start or end with a space")

    lowered = password.lower()
    if lowered in COMMON_PASSWORDS:
        errors.append("not be a commonly used password")

    # Reject passwords that contain personal info (email local part, username,
    # or any name part of 3+ characters).
    personal_bits: set[str] = set()
    if email:
        personal_bits.add(email.split("@")[0].lower())
    if username:
        personal_bits.add(username.lower())
    if fullname:
        personal_bits.update(part.lower() for part in fullname.split())
    if any(len(bit) >= 3 and bit in lowered for bit in personal_bits):
        errors.append("not contain your name, username, or email")

    return errors


def enforce_password_policy(
    password: str,
    *,
    email: str | None = None,
    fullname: str | None = None,
    username: str | None = None,
) -> None:
    """Raise a 422 with a readable message if the password breaks the policy."""
    errors = password_policy_errors(
        password, email=email, fullname=fullname, username=username
    )
    if errors:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Password must " + ", ".join(errors) + ".",
        )
