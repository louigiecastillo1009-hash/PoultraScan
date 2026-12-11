// Turns the verify-email API result (or error) into the page state to show.
// Pure, so every branch is unit-tested without a browser.
//
// States: signedIn | verifiedNoSession | otherAccount | used | expired | invalid | retry
export function outcomeFromResponse(data) {
  if (data?.verified && data?.session) return 'signedIn';
  if (data?.verified && data?.reason === 'OTHER_ACCOUNT_SIGNED_IN') return 'otherAccount';
  if (data?.verified) return 'verifiedNoSession';   // SESSION_FAILED or anything else: verified, but sign in normally
  return 'invalid';
}

export function outcomeFromError(error) {
  if (error?.code === 'expired') return 'expired';
  if (error?.code === 'used') return 'used';
  if (error?.code === 'invalid') return 'invalid';
  if (error?.status === 429) return 'retry';
  if (error?.kind || !error?.status) return 'retry';  // timeout / network / server: nothing was consumed, safe to try again
  return 'invalid';
}

// Where to go once the person is signed in. Fixed destinations only: never taken from the URL,
// so a crafted link cannot redirect anywhere else. (There is no separate onboarding step in this app.)
export const AFTER_VERIFY_PATH = '/dashboard';
