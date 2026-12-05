import { APPLICATION_STATUS_LABELS, STATUS_CLASSES, labelize } from "../lib/format";

export default function StatusBadge({
  status,
  label,
}: {
  status: string;
  label?: string;
}) {
  const classes = STATUS_CLASSES[status] ?? "bg-slate-100 text-slate-600 border-slate-200";
  const text =
    label ??
    APPLICATION_STATUS_LABELS[status as keyof typeof APPLICATION_STATUS_LABELS] ??
    labelize(status);

  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${classes}`}
    >
      {text}
    </span>
  );
}
