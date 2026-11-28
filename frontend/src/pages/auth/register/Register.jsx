import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  FiAlertCircle,
  FiLock,
  FiMail,
  FiShield,
  FiUser,
} from "react-icons/fi";
import { useAuth } from "../hooks/useAuth";
import {
  AuthLayout,
  AuthCard,
  AuthField,
  AuthSubmitButton,
  AuthStatusIcon,
  PasswordChecklist,
} from "../components";
import ResendVerification from "../components/ResendVerification";
import { evaluatePassword } from "../utils/passwordPolicy";
import {
  InfoModal,
  PrivacyPolicyContent,
  TermsOfServiceContent,
} from "../../../components";

function CheckEmailModal({ email, onDone }) {
  return (
    <div className="auth-scope fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-[#101107]/60 backdrop-blur-sm" />

      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="check-email-title"
        className="relative w-full max-w-sm overflow-hidden rounded-[28px] border border-[#101107]/10 bg-[#FCFDF7] p-7 text-center shadow-[0_40px_90px_-40px_rgba(16,17,7,0.75)] sm:p-8"
      >
        <span
          aria-hidden="true"
          className="absolute inset-x-10 top-0 h-px bg-gradient-to-r from-transparent via-[#B1A03E]/70 to-transparent"
        />

        <AuthStatusIcon icon={FiMail} />

        <h2
          id="check-email-title"
          className="auth-display mt-5 text-[26px] font-semibold leading-tight tracking-[-0.03em] text-[#101107]"
        >
          Check your inbox
        </h2>
        <p className="mt-2 text-[13.5px] leading-6 text-[#555743]">
          We sent a verification link to{" "}
          <span className="font-semibold break-all text-[#101107]">{email}</span>.
          Click it to activate your account, then sign in. The link expires in 24 hours.
        </p>

        <div className="mt-6">
          <AuthSubmitButton type="button" label="Go to sign in" onClick={onDone} />
        </div>

        <p className="mt-4 text-[12px] text-[#6B6E58]">Didn't get it? Check spam, or</p>
        <ResendVerification email={email} className="mt-1" />
      </div>
    </div>
  );
}

export default function Register() {
  const { register, loading, error } = useAuth();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [termsAccepted, setTermsAccepted] = useState(false);
  const [formError, setFormError] = useState("");
  const [showSuccess, setShowSuccess] = useState(false);
  const [legalDoc, setLegalDoc] = useState(null); // null | "terms" | "privacy"

  const passwordEvaluation = evaluatePassword(password, { email, fullname: fullName });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormError("");

    if (!passwordEvaluation.isValid) {
      setFormError("Please choose a stronger password that meets all the requirements below.");
      return;
    }

    if (password !== confirmPassword) {
      setFormError("Passwords do not match!");
      return;
    }

    const username = email.split("@")[0];

    try {
      await register({
        fullname: fullName,
        username,
        email,
        password,
      });
      setShowSuccess(true);
    } catch (err) {
      setFormError(err.message || "Registration failed. Please try again.");
    }
  };

  return (
    <>
      <AuthLayout>
        <AuthCard
          eyebrow="Create your account"
          title="Start with a clearer view"
          subtitle="Set up your account to organize scans, health notes, and farm records in one place."
        >
          <form onSubmit={handleSubmit} className="space-y-3.5">
            {(formError || error) && (
              <div
                role="alert"
                className="flex items-start gap-2.5 rounded-2xl border border-[#B3261E]/20 bg-[#FDF3F0] px-3.5 py-2.5 text-[12px] leading-5 text-[#8A2B20]"
              >
                <FiAlertCircle
                  aria-hidden="true"
                  className="mt-0.5 shrink-0 text-[15px]"
                />
                <span>{formError || error}</span>
              </div>
            )}

            <AuthField
              id="register-full-name"
              name="fullName"
              label="Full name"
              icon={FiUser}
              type="text"
              autoComplete="name"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
            />

            <AuthField
              id="register-email"
              name="email"
              label="Email address"
              icon={FiMail}
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />

            <AuthField
              id="register-password"
              name="password"
              label="Password"
              icon={FiLock}
              type="password"
              autoComplete="new-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              password
            />

            <PasswordChecklist password={password} evaluation={passwordEvaluation} />

            <AuthField
              id="register-confirm-password"
              name="confirmPassword"
              label="Confirm password"
              icon={FiShield}
              type="password"
              autoComplete="new-password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              password
            />

            <div className="flex items-start gap-2.5 pt-0.5">
              <input
                id="terms"
                name="terms"
                required
                type="checkbox"
                checked={termsAccepted}
                onChange={(e) => setTermsAccepted(e.target.checked)}
                className="mt-0.5 h-4 w-4 shrink-0 cursor-pointer rounded border-[#101107]/25 accent-[#6E8C56] focus:ring-[#6E8C56]"
              />
              <p className="text-[11.5px] leading-5 text-[#555743]">
                <label htmlFor="terms" className="cursor-pointer">
                  I agree to the
                </label>{" "}
                <button
                  type="button"
                  onClick={() => setLegalDoc("terms")}
                  className="font-semibold text-[#564F1E] underline decoration-[#564F1E]/30 underline-offset-2 transition-colors hover:text-[#101107] hover:decoration-[#101107]/50"
                >
                  Terms of Service
                </button>{" "}
                and{" "}
                <button
                  type="button"
                  onClick={() => setLegalDoc("privacy")}
                  className="font-semibold text-[#564F1E] underline decoration-[#564F1E]/30 underline-offset-2 transition-colors hover:text-[#101107] hover:decoration-[#101107]/50"
                >
                  Privacy Policy
                </button>
                .
              </p>
            </div>

            <AuthSubmitButton
              label="Create account"
              loadingLabel="Creating account..."
              loading={loading}
            />
          </form>

          <p className="mt-6 border-t border-[#101107]/10 pt-5 text-center text-[13px] text-[#555743]">
            Already have an account?{" "}
            <Link
              to="/login"
              className="font-semibold text-[#564F1E] underline-offset-4 transition-colors hover:text-[#101107] hover:underline"
            >
              Sign in
            </Link>
          </p>
        </AuthCard>
      </AuthLayout>

      {showSuccess && (
        <CheckEmailModal email={email} onDone={() => navigate("/login")} />
      )}

      <InfoModal
        isOpen={legalDoc === "terms"}
        onClose={() => setLegalDoc(null)}
        title="Terms of Service"
      >
        <TermsOfServiceContent />
      </InfoModal>

      <InfoModal
        isOpen={legalDoc === "privacy"}
        onClose={() => setLegalDoc(null)}
        title="Privacy Policy"
      >
        <PrivacyPolicyContent />
      </InfoModal>
    </>
  );
}
