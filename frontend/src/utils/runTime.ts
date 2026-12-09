/** Race times as people type them ("28:45", "1:52:10") and back. */

/** Seconds from "mm:ss" or "h:mm:ss"; null when it isn't a time. */
export function parseRunTime(text: string): number | null {
  const parts = text.trim().split(':');
  if (parts.length < 2 || parts.length > 3 || parts.some((p) => !/^\d{1,3}$/.test(p))) return null;
  const numbers = parts.map(Number);
  const [h, m, s] = numbers.length === 3 ? numbers : [0, ...numbers];
  if (m > 59 && numbers.length === 3) return null;
  if (s > 59) return null;
  const total = h * 3600 + m * 60 + s;
  return total > 0 ? total : null;
}

/** "28:45" or "1:52:10". */
export function formatRunTime(seconds: number): string {
  const total = Math.round(seconds);
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  const pad = (n: number) => String(n).padStart(2, '0');
  return h ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
}

/** "6:15 /km". */
export function formatPace(secondsPerKm: number): string {
  return `${formatRunTime(secondsPerKm)} /km`;
}
