import { useId } from "react";

/**
 * Teammate Matcher mark: two overlapping circles (two teammates)
 * with the overlap filled in (the match).
 */
export default function Logo({ className = "h-9 w-9" }: { className?: string }) {
  const id = useId();
  const clipId = `${id}-lens`;
  const bgId = `${id}-bg`;
  return (
    <svg viewBox="0 0 36 36" className={className} role="img" aria-label="Teammate Matcher logo">
      <defs>
        <linearGradient id={bgId} x1="0" y1="0" x2="36" y2="36" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#0d9488" />
          <stop offset="1" stopColor="#0ea5e9" />
        </linearGradient>
        <clipPath id={clipId}>
          <circle cx="23" cy="18" r="8" />
        </clipPath>
      </defs>
      <rect width="36" height="36" rx="10" fill={`url(#${bgId})`} />
      <circle cx="13" cy="18" r="8" fill="none" stroke="#fff" strokeOpacity="0.9" strokeWidth="2.5" />
      <circle cx="23" cy="18" r="8" fill="none" stroke="#fff" strokeOpacity="0.9" strokeWidth="2.5" />
      <circle cx="13" cy="18" r="8" fill="#fff" clipPath={`url(#${clipId})`} />
    </svg>
  );
}
