import { apiFetch } from "./client";
import type {
  AdminCreateInput,
  AdminUser,
  AdminUserDetail,
  Application,
  IncomingApplication,
  LoginInput,
  MatchBreakdown,
  ProfileUpdate,
  ProjectCard,
  ProjectCreateInput,
  ProjectDetail,
  ProjectFilters,
  ProjectUpdateInput,
  PublicUser,
  RecommendedSlot,
  RoleSlot,
  RoleSlotUpdateInput,
  SignupInput,
  Skill,
  SkillCategory,
  TokenResponse,
  User,
} from "../types";

function queryString(params: Record<string, string | number | undefined>): string {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== "") {
      search.set(key, String(value));
    }
  }
  const encoded = search.toString();
  return encoded ? `?${encoded}` : "";
}

export const api = {
  signup: (data: SignupInput) =>
    apiFetch<TokenResponse>("/auth/signup", { method: "POST", body: data, auth: false }),
  login: (data: LoginInput) =>
    apiFetch<TokenResponse>("/auth/login", { method: "POST", body: data, auth: false }),
  guest: () => apiFetch<TokenResponse>("/auth/guest", { method: "POST", auth: false }),
  me: () => apiFetch<User>("/auth/me"),

  updateProfile: (data: ProfileUpdate) =>
    apiFetch<User>("/users/me", { method: "PUT", body: data }),
  replaceSkills: (skillIds: number[]) =>
    apiFetch<User>("/users/me/skills", { method: "PUT", body: { skill_ids: skillIds } }),
  replaceSkillCategories: (categoryIds: number[]) =>
    apiFetch<User>("/users/me/skill-categories", {
      method: "PUT",
      body: { category_ids: categoryIds },
    }),
  publicUser: (id: string) => apiFetch<PublicUser>(`/users/${id}`),

  listSkills: (q?: string) => apiFetch<Skill[]>(`/skills${queryString({ q })}`),
  listSkillCategories: () => apiFetch<SkillCategory[]>("/skill-categories"),
  createSkill: (name: string) =>
    apiFetch<Skill>("/skills", { method: "POST", body: { name } }),

  listProjects: (filters: ProjectFilters = {}) =>
    apiFetch<ProjectCard[]>(
      `/projects${queryString({
        q: filters.q,
        skills: filters.skills,
        hours: filters.hours,
        type: filters.type,
        limit: filters.limit,
        offset: filters.offset,
      })}`,
    ),
  myProjects: () => apiFetch<ProjectCard[]>("/projects/mine"),
  getProject: (id: string | number) => apiFetch<ProjectDetail>(`/projects/${id}`),
  createProject: (data: ProjectCreateInput) =>
    apiFetch<ProjectDetail>("/projects", { method: "POST", body: data }),
  updateProject: (id: string | number, data: ProjectUpdateInput) =>
    apiFetch<ProjectDetail>(`/projects/${id}`, { method: "PUT", body: data }),
  deleteProject: (id: string | number) =>
    apiFetch<void>(`/projects/${id}`, { method: "DELETE" }),

  addRole: (
    projectId: string | number,
    data: { title: string; category: string; skill_ids: number[]; hrs_per_week: number },
  ) => apiFetch<RoleSlot>(`/projects/${projectId}/roles`, { method: "POST", body: data }),
  updateRole: (roleId: string | number, data: RoleSlotUpdateInput) =>
    apiFetch<RoleSlot>(`/roles/${roleId}`, { method: "PUT", body: data }),

  apply: (roleId: string | number, data: { pitch: string; link?: string | null }) =>
    apiFetch<Application>(`/roles/${roleId}/apply`, { method: "POST", body: data }),
  myApplications: () => apiFetch<Application[]>("/applications/mine"),
  withdraw: (id: string | number) =>
    apiFetch<Application>(`/applications/${id}`, { method: "DELETE" }),
  projectApplications: (projectId: string | number) =>
    apiFetch<IncomingApplication[]>(`/projects/${projectId}/applications`),
  accept: (id: string | number) =>
    apiFetch<IncomingApplication>(`/applications/${id}/accept`, { method: "POST" }),
  decline: (id: string | number) =>
    apiFetch<IncomingApplication>(`/applications/${id}/decline`, { method: "POST" }),

  recommended: () => apiFetch<RecommendedSlot[]>("/matches/recommended"),
  roleMatch: (roleId: string | number) => apiFetch<MatchBreakdown>(`/roles/${roleId}/match`),

  adminListUsers: (params: { q?: string; includeArchived?: boolean } = {}) =>
    apiFetch<AdminUser[]>(
      `/admin/users${queryString({
        q: params.q,
        include_archived: params.includeArchived ? "true" : undefined,
      })}`,
    ),
  adminGetUser: (id: string) => apiFetch<AdminUserDetail>(`/admin/users/${id}`),
  adminCreateAdmin: (data: AdminCreateInput) =>
    apiFetch<AdminUser>("/admin/admins", { method: "POST", body: data }),
  adminArchiveUser: (id: string) =>
    apiFetch<AdminUser>(`/admin/users/${id}/archive`, { method: "POST" }),
  adminRestoreUser: (id: string) =>
    apiFetch<AdminUser>(`/admin/users/${id}/restore`, { method: "POST" }),
  adminDeleteUser: (id: string) =>
    apiFetch<void>(`/admin/users/${id}`, { method: "DELETE" }),
  adminCreateCategory: (name: string) =>
    apiFetch<SkillCategory>("/admin/skill-categories", { method: "POST", body: { name } }),
  adminUpdateCategory: (id: number, name: string) =>
    apiFetch<SkillCategory>(`/admin/skill-categories/${id}`, { method: "PUT", body: { name } }),
  adminDeleteCategory: (id: number) =>
    apiFetch<void>(`/admin/skill-categories/${id}`, { method: "DELETE" }),
  adminCreateSkill: (name: string, categoryId: number) =>
    apiFetch<Skill>("/admin/skills", {
      method: "POST",
      body: { name, category_id: categoryId },
    }),
  adminUpdateSkill: (id: number, data: { name?: string; category_id?: number }) =>
    apiFetch<Skill>(`/admin/skills/${id}`, { method: "PUT", body: data }),
  adminDeleteSkill: (id: number) =>
    apiFetch<void>(`/admin/skills/${id}`, { method: "DELETE" }),
};
