import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { FiCheck, FiMail } from "react-icons/fi";
import { useAuth } from "../hooks/useAuth";
import {
  AuthLayout,
  AuthCard,
  AuthField,
  AuthAlert,
  AuthStatusIcon,
  AuthSubmitButton,
} from "../components";
import ResendVerification from "../components/ResendVerification";
import {
  AFTER_VERIFY_PATH,
  outcomeFromError,
  outcomeFromResponse,
} from "../utils/verifyOutcome";

// Opening the email link only shows this page. The token is used when the person presses the
// button, so mail previews and link scanners (which load pages but do not click) can't use it up
// or sign anyone in. The same press then signs them in: no password to type again.

const COPY = {
  confirm: ["Verify Email", "Confirm Your Email", "One tap and your account is ready."],
  verifying: ["Verify Email", "Verifying Email", "This only takes a moment."],
  signedIn: ["All Set", "Email Verified", "Your account is ready."],
  verifiedNoSession: ["All Set", "Email Verified", "Please sign in to continue."],
  otherAccount: ["All Set", "Email Verified", "Another account is signed in on this device."],
  used: ["Verify Email", "Link Already Used", "This link was already used."],
  expired: ["Verify Email", "Link Expired", "Request a new link below."],
  invalid: ["Verify Email", "Verification Failed", "This link isn't valid. Request a new one below."],
  retry: ["Verify Email", "Couldn't Verify Yet", "Please try again."],
};

function Spinner() {
  return (
    <div className="flex justify-center py-6" role="status" aria-label="Loading">
      <span className="h-8 w-8 animate-spin rounded-full border-2 border-[#6E8C56]/30 border-t-[#6E8C56]" />
    </div>
  );
}

export default function VerifyEmail() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { user, initializing, completeEmailVerification, logout } = useAuth();
  const token = searchParams.get("token");

  const [state, setState] = useState(token ? "confirm" : "invalid");
  const [message, setMessage] = useState("");
  const [email, setEmail] = useState("");
  const busy = useRef(false); // one request at a time: double taps can't send the token twice

  const confirm = async () => {
    if (busy.current || !token) return;
    busy.current = true;
    setState("verifying");
    setMessage("");
    try {
      const outcome = outcomeFromResponse(await completeEmailVerification(token));
      setState(outcome);
    } catch (err) {
      const outcome = outcomeFromError(err);
      setMessage(outcome === "retry" ? err.message : "");
      setState(outcome);
    } finally {
      busy.current = false;
    }
  };

  // Verified and signed in: move on automatically.
  useEffect(() => {
    if (state !== "signedIn") return undefined;
    const timer = setTimeout(() => navigate(AFTER_VERIFY_PATH, { replace: true }), 1200);
    return () => clearTimeout(timer);
  }, [state, navigate]);

  // A used link while already signed in (refresh, second click) just opens the app.
  useEffect(() => {
    if (state === "used" && !initializing && user) navigate(AFTER_VERIFY_PATH, { replace: true });
  }, [state, initializing, user, navigate]);

  const [eyebrow, title, subtitle] = COPY[state];
  const done = state === "signedIn" || state === "verifiedNoSession" || state === "otherAccount";

  return (
    <AuthLayout>
      <AuthCard eyebrow={eyebrow} title={title} subtitle={subtitle}>
        {state === "confirm" && (
          <div className="flex flex-col items-center text-center">
            <AuthStatusIcon icon={FiMail} />
            <div className="mt-6 w-full">
              <AuthSubmitButton type="button" label="Confirm Email" onClick={confirm} />
            </div>
          </div>
        )}

        {state === "verifying" && <Spinner />}

        {state === "signedIn" && (
          <div className="flex flex-col items-center text-center" role="status">
            <AuthStatusIcon icon={FiCheck} />
            <p className="mt-5 text-[13.5px] leading-6 text-[#555743]">Taking you to your dashboard…</p>
          </div>
        )}

        {state === "verifiedNoSession" && (
          <div className="flex flex-col items-center text-center">
            <AuthStatusIcon icon={FiCheck} />
            <div className="mt-6 w-full">
              <AuthSubmitButton type="button" label="Go to Sign In" onClick={() => navigate("/login", { replace: true })} />
            </div>
          </div>
        )}

        {state === "otherAccount" && (
          <div className="space-y-3.5">
            <AuthAlert tone="info">
              Your email is verified. Sign out of the other account, then sign in with this one.
            </AuthAlert>
            <AuthSubmitButton
              type="button"
              label="Sign Out"
              onClick={async () => {
                try { await logout(); } catch { /* signed out locally either way */ }
                navigate("/login", { replace: true });
              }}
            />
          </div>
        )}

        {state === "used" && !user && (
          <div className="space-y-3.5">
            <AuthAlert tone="info">Your email may already be verified. Try signing in.</AuthAlert>
            <AuthSubmitButton type="button" label="Go to Sign In" onClick={() => navigate("/login")} />
          </div>
        )}

        {state === "retry" && (
          <div className="space-y-3.5">
            <AuthAlert tone="warning">{message || "Something went wrong. Please try again."}</AuthAlert>
            <AuthSubmitButton type="button" label="Try Again" onClick={confirm} />
          </div>
        )}

        {(state === "expired" || state === "invalid") && (
          <div className="space-y-3.5">
            <AuthAlert tone="warning">
              {state === "expired" ? "This link has expired." : "This link isn't valid."}
            </AuthAlert>
            <AuthField
              id="verify-email-address"
              name="email"
              label="Email"
              icon={FiMail}
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
            <ResendVerification email={email} className="px-1" />
          </div>
        )}

        {!done && state !== "verifying" && state !== "confirm" && (
          <p className="mt-6 border-t border-[#101107]/10 pt-5 text-center text-[13px] text-[#555743]">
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
