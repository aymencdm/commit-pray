import { useEffect, useState } from "react";

// Ring color by score, same thresholds as scoreClasses() in lib/format.ts.
function ringColors(score: number) {
  if (score >= 75) return { stroke: "#10b981", track: "#d1fae5", text: "text-emerald-700" };
  if (score >= 45) return { stroke: "#f59e0b", track: "#fef3c7", text: "text-amber-700" };
  return { stroke: "#94a3b8", track: "#e2e8f0", text: "text-slate-600" };
}

/**
 * Circular match score: the ring fills and the number counts up on mount.
 * Pure frontend; it only animates the score the API already returns.
 */
export default function ScoreRing({
  score,
  size = 56,
  label,
}: {
  score: number;
  size?: number;
  label?: string;
}) {
  const [shown, setShown] = useState(0);

  useEffect(() => {
    const reduce = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
    if (reduce) {
      setShown(score);
      return;
    }
    let frame = 0;
    const start = performance.now();
    const duration = 700;
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / duration);
      setShown(Math.round(score * (1 - Math.pow(1 - t, 3))));
      if (t < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [score]);

  const stroke = 5;
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const colors = ringColors(score);

  return (
    <div
      className="relative grid shrink-0 place-items-center"
      style={{ width: size, height: size }}
      role="img"
      aria-label={`Match score ${score} out of 100`}
    >
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke={colors.track} strokeWidth={stroke} />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={colors.stroke}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={circumference * (1 - shown / 100)}
        />
      </svg>
      <div className={`absolute inset-0 grid place-content-center text-center ${colors.text}`}>
        <span className="text-base font-black leading-none">{shown}</span>
        {label ? <span className="mt-0.5 text-[9px] font-semibold uppercase leading-none">{label}</span> : null}
      </div>
    </div>
  );
}
