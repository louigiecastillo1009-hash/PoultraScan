// Mirrors backend/utils/password_policy.py. The backend is the source of truth;
// this just gives users live feedback before they submit.

export const PASSWORD_RULES = [
  { id: "length", label: "At least 8 characters", test: (p) => p.length >= 8 },
  { id: "lower", label: "A lowercase letter", test: (p) => /[a-z]/.test(p) },
  { id: "upper", label: "An uppercase letter", test: (p) => /[A-Z]/.test(p) },
  { id: "number", label: "A number", test: (p) => /\d/.test(p) },
  { id: "symbol", label: "A symbol (! @ # $ %)", test: (p) => /[^A-Za-z0-9]/.test(p) },
];

const MAX_BYTES = 72;

export function evaluatePassword(password, { email = "", fullname = "" } = {}) {
  const value = password || "";
  const rules = PASSWORD_RULES.map((rule) => ({ ...rule, passed: rule.test(value) }));

  const extraErrors = [];
  if (new TextEncoder().encode(value).length > MAX_BYTES) {
    extraErrors.push("Password is too long (max 72 characters).");
  }
  if (value && value !== value.trim()) {
    extraErrors.push("Password can't start or end with a space.");
  }

  const lowered = value.toLowerCase();
  const personal = [
    email.split("@")[0],
    ...fullname.split(/\s+/),
  ]
    .map((s) => s.toLowerCase())
    .filter((s) => s.length >= 3);
  if (personal.some((bit) => lowered.includes(bit))) {
    extraErrors.push("Password can't contain your name or email.");
  }

  const passedCount = rules.filter((r) => r.passed).length;
  const isValid = passedCount === rules.length && extraErrors.length === 0;

  return { rules, extraErrors, passedCount, isValid };
}
