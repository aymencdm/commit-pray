import { apiFetch } from "./client";
import type {
  Application,
  IncomingApplication,
  LoginInput,
  MatchBreakdown,
  ProfileUpdate,
  ProjectCard,
  ProjectCreateInput,
  ProjectDetail,
  ProjectFilters,
  PublicUser,
  RecommendedSlot,
  SignupInput,
  Skill,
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
  publicUser: (id: string) => apiFetch<PublicUser>(`/users/${id}`),

  listSkills: (q?: string) => apiFetch<Skill[]>(`/skills${queryString({ q })}`),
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
  updateProject: (id: string | number, data: Partial<ProjectCreateInput>) =>
    apiFetch<ProjectDetail>(`/projects/${id}`, { method: "PUT", body: data }),
  deleteProject: (id: string | number) =>
    apiFetch<void>(`/projects/${id}`, { method: "DELETE" }),

  addRole: (projectId: string | number, data: unknown) =>
    apiFetch<unknown>(`/projects/${projectId}/roles`, { method: "POST", body: data }),
  updateRole: (roleId: string | number, data: unknown) =>
    apiFetch<unknown>(`/roles/${roleId}`, { method: "PUT", body: data }),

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
};
