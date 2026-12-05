// Circular match score. The ring fills in proportion to the score so a lead can
// compare candidates at a glance; colour tiers match scoreClasses() in lib/format.
export default function ScoreRing({
  score,
  size = 56,
  label,
}: {
  score: number;
  size?: number;
  label?: string;
}) {
  const stroke = Math.max(4, Math.round(size / 11));
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const clamped = Math.max(0, Math.min(100, score));
  const color = score >= 75 ? "#0f7658" : score >= 45 ? "#e9a216" : "#8fa29c";

  return (
    <div
      className="relative shrink-0"
      style={{ width: size, height: size }}
      role="img"
      aria-label={`Match score ${score} out of 100`}
    >
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke="#e5ece9" strokeWidth={stroke} />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={circumference * (1 - clamped / 100)}
          style={{ transition: "stroke-dashoffset 600ms ease" }}
        />
      </svg>
      <div className="absolute inset-0 grid place-items-center text-center leading-none">
        <span className="font-display font-extrabold text-slate-900" style={{ fontSize: size * 0.32 }}>
          {score}
        </span>
        {label ? (
          <span className="-mt-3 text-[9px] font-semibold text-slate-500">{label}</span>
        ) : null}
      </div>
    </div>
  );
}
