// Runs photo optimisation off the main thread. One job per worker; the page terminates the worker to cancel.
import { optimize } from './imageCodec.js';

self.onmessage = async (event) => {
  const { blob, limits } = event.data;
  try {
    const result = await optimize(blob, limits);
    self.postMessage({ ok: true, result });
  } catch (error) {
    self.postMessage({ ok: false, message: String((error && error.message) || error) });
  }
};
