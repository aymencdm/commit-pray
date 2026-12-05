import type { ApplicationStatus, ProjectType, RoleCategory } from "../types";

export const PROJECT_TYPE_LABELS: Record<ProjectType, string> = {
  hackathon: "Hackathon",
  class_project: "Class Project",
  startup: "Startup",
  research: "Research",
};

// Colors per project type: label text, and the gradient strip on project cards.
export const PROJECT_TYPE_STYLES: Record<ProjectType, { text: string; strip: string }> = {
  hackathon: { text: "text-violet-600", strip: "from-violet-500 to-fuchsia-400" },
  class_project: { text: "text-sky-600", strip: "from-sky-500 to-cyan-400" },
  startup: { text: "text-amber-600", strip: "from-amber-500 to-orange-400" },
  research: { text: "text-emerald-600", strip: "from-emerald-500 to-teal-400" },
};

export const PROJECT_TYPES: ProjectType[] = [
  "hackathon",
  "class_project",
  "startup",
  "research",
];

export const HOUR_BUCKETS = ["0-5", "6-10", "11-20", "20+"] as const;

export const ROLE_CATEGORIES: RoleCategory[] = [
  "backend",
  "frontend",
  "fullstack",
  "mobile",
  "ui_ux_design",
  "data_science",
  "ml_ai",
  "embedded_electronics",
  "robotics_hardware",
  "qa_testing",
  "product_management",
  "business_marketing",
  "writing_content",
  "other",
];

export const ROLE_CATEGORY_LABELS: Record<RoleCategory, string> = {
  backend: "Backend",
  frontend: "Frontend",
  fullstack: "Fullstack",
  mobile: "Mobile",
  ui_ux_design: "UI/UX Design",
  data_science: "Data Science",
  ml_ai: "ML / AI",
  embedded_electronics: "Embedded Electronics",
  robotics_hardware: "Robotics / Hardware",
  qa_testing: "QA Testing",
  product_management: "Product Management",
  business_marketing: "Business / Marketing",
  writing_content: "Writing / Content",
  other: "Other",
};

export function categoryLabel(value: string): string {
  return ROLE_CATEGORY_LABELS[value as RoleCategory] ?? labelize(value);
}

export const APPLICATION_STATUS_LABELS: Record<ApplicationStatus, string> = {
  pending: "Pending",
  accepted: "Accepted",
  declined: "Declined",
  withdrawn: "Withdrawn",
};

export const AVAILABILITY_LABELS: Record<string, string> = {
  looking_for_team: "Looking for a team",
  open_to_offers: "Open to offers",
  not_available: "Not available",
};

export function labelize(value: string): string {
  return value
    .replace(/_/g, " ")
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

export function initials(name: string): string {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? "")
    .join("");
}

export function formatDate(value: string): string {
  return new Date(value).toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export function scoreClasses(score: number): string {
  if (score >= 75) return "bg-emerald-50 text-emerald-700 border-emerald-200";
  if (score >= 45) return "bg-amber-50 text-amber-700 border-amber-200";
  return "bg-slate-100 text-slate-600 border-slate-200";
}

export const STATUS_CLASSES: Record<string, string> = {
  pending: "bg-amber-50 text-amber-700 border-amber-200",
  accepted: "bg-emerald-50 text-emerald-700 border-emerald-200",
  declined: "bg-red-50 text-red-700 border-red-200",
  withdrawn: "bg-slate-100 text-slate-600 border-slate-200",
  active: "bg-emerald-50 text-emerald-700 border-emerald-200",
  full: "bg-brand-50 text-brand-700 border-brand-200",
  closed: "bg-slate-100 text-slate-600 border-slate-200",
  open: "bg-emerald-50 text-emerald-700 border-emerald-200",
  filled: "bg-brand-50 text-brand-700 border-brand-200",
};
