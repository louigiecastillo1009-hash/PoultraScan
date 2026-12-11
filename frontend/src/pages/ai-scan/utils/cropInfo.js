/**
 * How much of the camera frame an `object-fit: cover` preview hides.
 *
 * The preview may crop the picture to fill the screen, but the validated and captured image is always
 * the FULL video frame, so cropping never changes detection or measurement; it only changes what the
 * user can see. When the hidden share is large the preview defaults to "fit" (whole frame visible) so
 * the user can see the whole chicken and any calibration marker while framing.
 *
 * Pure function: no DOM access.
 */
export function cropFraction(containerW, containerH, videoW, videoH) {
  if (!(containerW > 0 && containerH > 0 && videoW > 0 && videoH > 0)) return 0;
  const scale = Math.max(containerW / videoW, containerH / videoH);
  const shown = (videoW * scale) * (videoH * scale);
  return Math.max(0, 1 - (containerW * containerH) / shown);
}

/**
 * Above this hidden share the preview defaults to showing the whole frame ("fit"). Hidden edges still
 * count in validation, so a large crop could produce guidance ("2 chickens") about birds the user
 * cannot see. 20% keeps tall phones edge to edge while 16:9 feeds on portrait screens show it all.
 */
export const MAX_DEFAULT_CROP = 0.2;

export function defaultFill(containerW, containerH, videoW, videoH) {
  return cropFraction(containerW, containerH, videoW, videoH) <= MAX_DEFAULT_CROP;
}
