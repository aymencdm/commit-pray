export type Id = string;

export type ProjectType = "hackathon" | "class_project" | "startup" | "research";

export type AvailabilityStatus = "looking_for_team" | "open_to_offers" | "not_available";

export type RoleCategory =
  | "backend"
  | "frontend"
  | "fullstack"
  | "mobile"
  | "ui_ux_design"
  | "data_science"
  | "ml_ai"
  | "embedded_electronics"
  | "robotics_hardware"
  | "qa_testing"
  | "product_management"
  | "business_marketing"
  | "writing_content"
  | "other";

export type ProjectStatus = "active" | "full" | "closed";
export type SlotStatus = "open" | "filled" | "closed";
export type ApplicationStatus = "pending" | "accepted" | "declined" | "withdrawn";

export interface Skill {
  id: Id;
  name: string;
  is_custom: boolean;
}

export interface User {
  id: Id;
  email: string;
  name: string;
  major: string | null;
  avatar_url: string | null;
  availability_status: AvailabilityStatus;
  weekly_hours: number;
  motivations: ProjectType[];
  portfolio_url: string | null;
  github_url: string | null;
  is_guest: boolean;
  created_at: string;
  skills: Skill[];
}

export interface PublicUser {
  id: Id;
  name: string;
  major: string | null;
  avatar_url: string | null;
  availability_status: AvailabilityStatus;
  weekly_hours: number;
  motivations: ProjectType[];
  portfolio_url: string | null;
  github_url: string | null;
  created_at: string;
  skills: Skill[];
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface MatchBreakdown {
  score: number;
  skills_matched: string[];
  skills_missing: string[];
  availability_ok: boolean;
  hours_needed: number;
  hours_available: number;
  motivation_ok: boolean;
  explanation: string;
}

export interface RoleSlot {
  id: Id;
  title: string;
  category: RoleCategory;
  hrs_per_week: number;
  status: SlotStatus;
  filled_by_user_id: Id | null;
  created_at: string;
  skills: Skill[];
  my_match: MatchBreakdown | null;
  my_application_status: ApplicationStatus | null;
}

export interface TeamMember {
  user_id: Id;
  name: string;
  major: string | null;
  role_slot_id: Id | null;
  role_title: string | null;
}

export interface BestMatch {
  role_slot_id: Id;
  role_title: string;
  score: number;
}

export interface ProjectCard {
  id: Id;
  title: string;
  description: string;
  type: ProjectType;
  status: ProjectStatus;
  max_members: number;
  member_count: number;
  open_role_count: number;
  open_roles: string[];
  skills: string[];
  best_match: BestMatch | null;
  created_at: string;
}

export interface ProjectDetail {
  id: Id;
  title: string;
  description: string;
  type: ProjectType;
  status: ProjectStatus;
  max_members: number;
  member_count: number;
  created_at: string;
  owner: PublicUser;
  members: TeamMember[];
  role_slots: RoleSlot[];
  missing_categories: RoleCategory[];
  missing_skills: string[];
  is_owner: boolean;
}

export interface Application {
  id: Id;
  role_slot_id: Id;
  role_title: string;
  project_id: Id;
  project_title: string;
  applicant_id: Id;
  pitch: string;
  link: string | null;
  status: ApplicationStatus;
  score: number;
  breakdown: MatchBreakdown;
  created_at: string;
}

export interface IncomingApplication extends Application {
  applicant: PublicUser;
}

export interface RecommendedSlot {
  project_id: Id;
  project_title: string;
  project_type: ProjectType;
  role_slot_id: Id;
  role_title: string;
  category: RoleCategory;
  hrs_per_week: number;
  skills: Skill[];
  match: MatchBreakdown;
}

export interface SignupInput {
  email: string;
  password: string;
  name: string;
  major?: string | null;
}

export interface LoginInput {
  email: string;
  password: string;
}

export interface ProfileUpdate {
  name?: string;
  major?: string | null;
  availability_status?: AvailabilityStatus;
  weekly_hours?: number;
  motivations?: ProjectType[];
  portfolio_url?: string | null;
  github_url?: string | null;
}

export interface RoleSlotInput {
  title: string;
  category: RoleCategory;
  skill_ids: Id[];
  hrs_per_week: number;
}

export interface ProjectCreateInput {
  title: string;
  description: string;
  type: ProjectType;
  max_members: number;
  role_slots: RoleSlotInput[];
}

export interface ProjectFilters {
  q?: string;
  skills?: string;
  hours?: string;
  type?: string;
  limit?: number;
  offset?: number;
}
