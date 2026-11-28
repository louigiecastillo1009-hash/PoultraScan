import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { FiCheck, FiMail } from "react-icons/fi";
import { verifyEmail } from "../api/auth";
import {
  AuthLayout,
  AuthCard,
  AuthField,
  AuthAlert,
  AuthStatusIcon,
  AuthSubmitButton,
} from "../components";
import ResendVerification from "../components/ResendVerification";

export default function VerifyEmail() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const token = searchParams.get("token");

  const [status, setStatus] = useState(token ? "verifying" : "invalid"); // verifying | success | invalid
  const [error, setError] = useState(
    token ? "" : "This verification link is missing its token.",
  );
  const [email, setEmail] = useState("");
  // React StrictMode runs effects twice in dev; the token is single-use, so
  // make sure we only submit it once.
  const submitted = useRef(false);

  useEffect(() => {
    if (!token || submitted.current) return;
    submitted.current = true;

    verifyEmail(token)
      .then(() => setStatus("success"))
      .catch((err) => {
        setError(err.message || "This verification link is invalid or has expired.");
        setStatus("invalid");
      });
  }, [token]);

  const titles = {
    verifying: ["Email verification", "Verifying your email...", "Hang tight, this only takes a moment."],
    success: ["All set", "Email verified", "Your email address has been confirmed."],
    invalid: ["Email verification", "Link not valid", "Request a fresh verification link below."],
  };
  const [eyebrow, title, subtitle] = titles[status];

  return (
    <AuthLayout>
      <AuthCard eyebrow={eyebrow} title={title} subtitle={subtitle}>
        {status === "verifying" && (
          <div className="flex justify-center py-6">
            <span className="h-8 w-8 animate-spin rounded-full border-2 border-[#6E8C56]/30 border-t-[#6E8C56]" />
          </div>
        )}

        {status === "success" && (
          <div className="flex flex-col items-center text-center">
            <AuthStatusIcon icon={FiCheck} />
            <p className="mt-5 max-w-[19rem] text-[13.5px] leading-6 text-[#555743]">
              You can now sign in to your Poultry Scan AI account.
            </p>
            <div className="mt-6 w-full">
              <AuthSubmitButton type="button" label="Go to sign in" onClick={() => navigate("/login")} />
            </div>
          </div>
        )}

        {status === "invalid" && (
          <div className="space-y-3.5">
            <AuthAlert tone="warning">{error}</AuthAlert>
            <AuthField
              id="verify-email-address"
              name="email"
              label="Email address"
              icon={FiMail}
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
            <ResendVerification email={email} className="px-1" />
          </div>
        )}

        {status !== "success" && (
          <p className="mt-6 border-t border-[#101107]/10 pt-5 text-center text-[13px] text-[#555743]">
            <Link
              to="/login"
              className="font-semibold text-[#564F1E] underline-offset-4 transition-colors hover:text-[#101107] hover:underline"
            >
              Back to sign in
            </Link>
          </p>
        )}
      </AuthCard>
    </AuthLayout>
  );
}
