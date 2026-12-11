// Enhanced Scan (two photos of one chicken): pure step logic so every rule is unit-tested.
// State: { side: File|null, top: File|null, sameChicken: boolean }

export const STEPS = ['side', 'top', 'review'];

export const STEP_TEXT = {
  side: {
    title: 'Photo 1 of 2: side view',
    help: 'Show the whole chicken from the side.',
  },
  top: {
    title: 'Photo 2 of 2: top view',
    help: 'Now photograph the same chicken from above.',
  },
  review: {
    title: 'Check both photos',
    help: 'Make sure both photos show the same chicken.',
  },
};

export function initialState() {
  return { side: null, top: null, sameChicken: false };
}

/** The step the person should be on: first missing photo, otherwise the review. */
export function currentStep(state) {
  if (!state.side) return 'side';
  if (!state.top) return 'top';
  return 'review';
}

/** Adds or replaces one photo. Replacing the side photo means the top photo may be of a different bird. */
export function setPhoto(state, which, file) {
  if (!['side', 'top'].includes(which) || !file) return state;
  return { ...state, [which]: file, sameChicken: false };
}

/** Retake: removes that photo and any "same chicken" confirmation. */
export function retake(state, which) {
  if (!['side', 'top'].includes(which)) return state;
  return { ...state, [which]: null, sameChicken: false };
}

export function confirmSame(state, value) {
  if (!state.side || !state.top) return state;
  return { ...state, sameChicken: Boolean(value) };
}

/** Starting needs both photos and the person's own confirmation they show one chicken. */
export function canStart(state) {
  return Boolean(state.side && state.top && state.sameChicken);
}

/** Enhanced Scan is for one chicken at a time; Multiple Chicken Scan keeps its own workflow. */
export function enhancedAllowed(scanMode) {
  return scanMode === 'single';
}

/** Where each photo came from decides how the scan session is labelled. */
export function sourceOf(files) {
  return files.some((f) => f?.name?.startsWith?.('capture-')) ? 'WEBCAM' : 'UPLOAD';
}
