import { initials } from "../lib/format";

export default function Avatar({
  name,
  size = "md",
}: {
  name: string;
  size?: "sm" | "md" | "lg";
}) {
  const sizeClasses = {
    sm: "h-8 w-8 text-xs",
    md: "h-10 w-10 text-sm",
    lg: "h-16 w-16 text-xl",
  }[size];

  return (
    <span
      className={`grid shrink-0 place-items-center rounded-full bg-brand-100 font-bold text-brand-700 ${sizeClasses}`}
      aria-hidden="true"
    >
      {initials(name) || "?"}
    </span>
  );
}
