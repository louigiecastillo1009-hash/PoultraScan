// "Only the newest photo wins." start() returns a checker that is true only until the next start().
// Slow answers for an older photo see isCurrent() === false and must be discarded.
export function createLatestRun() {
  let token = 0;
  return {
    start() {
      token += 1;
      const mine = token;
      return () => mine === token;
    },
  };
}
