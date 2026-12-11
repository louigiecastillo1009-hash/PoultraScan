import { useState } from "react";
import {
  Link,
  useLocation,
  useNavigate,
  useSearchParams,
} from "react-router-dom";
import { FiCheck, FiLock, FiShield } from "react-icons/fi";
import { resetPassword } from "../api/auth";
import {
  AuthLayout,
  AuthCard,
  AuthField,
  AuthSubmitButton,
  AuthAlert,
  AuthStatusIcon,
  PasswordChecklist,
} from "../components";
import { evaluatePassword } from "../utils/passwordPolicy";

export default function ResetPassword() {
  const [searchParams] = useSearchParams();
  const location = useLocation();
  const navigate = useNavigate();
  const token = location.state?.token ?? searchParams.get("token");

  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [formError, setFormError] = useState(null);
  const [isSuccess, setIsSuccess] = useState(false);

  const passwordEvaluation = evaluatePassword(password);
  const passwordsMatch = !confirmPassword || password === confirmPassword;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormError(null);

    if (!passwordsMatch) {
      setFormError("Passwords don't match.");
      return;
    }
    if (!passwordEvaluation.isValid) {
      setFormError("Choose a stronger password that meets the requirements below.");
      return;
    }
    if (!token) {
      setFormError(
        "Invalid reset link. Request New Code.",
      );
      return;
    }

    setLoading(true);
    try {
      await resetPassword({ token, newPassword: password });
      setIsSuccess(true);
    } catch (err) {
      setFormError(err.message || "Couldn't reset password. Try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout>
      <AuthCard
        eyebrow={isSuccess ? "All Set" : "Security"}
        title={isSuccess ? "Password Updated" : "New Password"}
        subtitle={
          isSuccess
            ? "Your password has been changed."
            : "Choose a strong, new password."
        }
      >
        {isSuccess ? (
          <div className="flex flex-col items-center text-center">
            <AuthStatusIcon icon={FiCheck} />

            <p className="mt-5 max-w-[19rem] text-[13.5px] leading-6 text-[#555743]">
              You can now sign in with your new password.
            </p>

            <div className="mt-6 w-full">
              <AuthSubmitButton
                type="button"
                label="Go to Sign In"
                onClick={() => navigate("/login")}
              />
            </div>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-3.5">
            {!token && (
              <AuthAlert tone="warning">
                This reset link is invalid or missing a token.{" "}
                <Link
                  to="/forgot-password"
                  className="font-semibold underline underline-offset-2 hover:text-[#101107]"
                >
                  Request New Code
                </Link>
                .
              </AuthAlert>
            )}

            {formError && <AuthAlert>{formError}</AuthAlert>}

            <AuthField
              id="new-password"
              name="new-password"
              label="New Password"
              icon={FiLock}
              type="password"
              autoComplete="new-password"
              value={password}
              onChange={(e) => {
                setPassword(e.target.value);
                if (formError) setFormError(null);
              }}
              password
            />

            <AuthField
              id="confirm-password"
              name="confirm-password"
              label="Confirm Password"
              icon={FiShield}
              type="password"
              autoComplete="new-password"
              value={confirmPassword}
              onChange={(e) => {
                setConfirmPassword(e.target.value);
                if (formError) setFormError(null);
              }}
              password
            />

            {!passwordsMatch && (
              <p className="-mt-1 px-1 text-[11.5px] font-medium text-[#B3261E]">
                Passwords don't match.
              </p>
            )}

            <PasswordChecklist password={password} evaluation={passwordEvaluation} />

            <AuthSubmitButton
              label="Reset Password"
              loadingLabel="Resetting..."
              loading={loading}
              disabled={!token}
            />
          </form>
        )}

        {!isSuccess && (
          <p className="mt-6 border-t border-[#101107]/10 pt-5 text-center text-[13px] text-[#555743]">
            Remembered your password?{" "}
            <Link
              to="/login"
              className="font-semibold text-[#564F1E] underline-offset-4 transition-colors hover:text-[#101107] hover:underline"
            >
              Back to Sign In
            </Link>
          </p>
        )}
      </AuthCard>
    </AuthLayout>
  );
}
