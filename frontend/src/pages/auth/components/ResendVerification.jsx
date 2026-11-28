import { useState } from "react";
import { resendVerification } from "../api/auth";
import AuthAlert from "./AuthAlert";

// Small inline "Resend verification email" action used on Login, Register
// success and the Verify Email page.
export default function ResendVerification({ email, className = "" }) {
  const [state, setState] = useState("idle"); // idle | sending | sent | error
  const [message, setMessage] = useState("");

  const handleResend = async () => {
    if (!email) return;
    setState("sending");
    try {
      const res = await resendVerification(email);
      setMessage(res?.message || "If your account isn't verified yet, we've sent a new link.");
      setState("sent");
    } catch (err) {
      setMessage(err.message || "Couldn't resend right now. Please try again shortly.");
      setState("error");
    }
  };

  return (
    <div className={className}>
      {state === "sent" || state === "error" ? (
        <AuthAlert tone={state === "sent" ? "success" : "error"}>{message}</AuthAlert>
      ) : (
        <button
          type="button"
          onClick={handleResend}
          disabled={!email || state === "sending"}
          className="text-[12.5px] font-semibold text-[#564F1E] underline underline-offset-4 transition-colors hover:text-[#101107] disabled:cursor-not-allowed disabled:opacity-50"
        >
          {state === "sending" ? "Sending..." : "Resend verification email"}
        </button>
      )}
    </div>
  );
}
