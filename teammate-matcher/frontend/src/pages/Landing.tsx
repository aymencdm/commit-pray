import { useState, type FormEvent } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { errorMessage } from "../api/client";
import { useToast } from "../components/Toast";

const steps = [
  { number: 1, title: "Connect", body: "Create a profile with your skills, availability, and what motivates you." },
  { number: 2, title: "Share", body: "Post your project and the specific roles your team still needs." },
  { number: 3, title: "Get Matched", body: "See explainable match scores and find the teammates who fit." },
];

export default function Landing() {
  const { user, loading, login, signup, guest } = useAuth();
  const navigate = useNavigate();
  const toast = useToast();

  const [mode, setMode] = useState<"login" | "signup">("login");
  const [identifier, setIdentifier] = useState("");
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [major, setMajor] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  if (loading) {
    return <div className="grid min-h-[60vh] place-items-center text-sm text-slate-500">Loading…</div>;
  }
  if (user) {
    return <Navigate to="/projects" replace />;
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);

    if (mode === "login" && !identifier.trim()) {
      setError("Enter your email or username.");
      return;
    }
    if (mode === "signup" && !email.trim()) {
      setError("Enter your university email.");
      return;
    }
    if (mode === "signup" && !/^[A-Za-z0-9_.-]{3,30}$/.test(username.trim())) {
      setError("Username must be 3-30 characters: letters, numbers, dot, dash, or underscore.");
      return;
    }
    if (mode === "signup" && !name.trim()) {
      setError("Enter your name.");
      return;
    }
    if (mode === "signup" && password.length < 8) {
      setError("Password must be at least 8 characters.");
      return;
    }
    if (mode === "login" && !password) {
      setError("Enter your password.");
      return;
    }

    setSubmitting(true);
    try {
      if (mode === "login") {
        await login({ identifier: identifier.trim(), password });
      } else {
        await signup({
          email: email.trim(),
          username: username.trim().toLowerCase(),
          password,
          name: name.trim(),
          major: major.trim() || null,
        });
      }
      navigate("/projects");
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setSubmitting(false);
    }
  }

  async function handleGuest() {
    setError(null);
    setSubmitting(true);
    try {
      await guest();
      navigate("/projects");
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="mx-auto grid max-w-6xl gap-10 px-4 py-12 lg:grid-cols-[1.1fr_0.9fr] lg:items-center lg:py-20">
      <section>
        <p className="mb-3 inline-flex rounded-full bg-brand-50 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-brand-700">
          OTC IdeaSprint · Challenge 02
        </p>
        <h1 className="text-4xl font-black tracking-tight text-slate-900 sm:text-5xl">
          Find Your Project <span className="text-brand-600">Dream Team</span>
        </h1>
        <p className="mt-4 max-w-xl text-lg text-slate-600">
          Stop hunting through group chats. Post the roles you need, apply to projects that fit,
          and see exactly why a match works.
        </p>

        <ol className="mt-8 grid gap-4 sm:grid-cols-3">
          {steps.map((step) => (
            <li key={step.number} className="card p-4">
              <span className="grid h-8 w-8 place-items-center rounded-full bg-brand-600 text-sm font-bold text-white">
                {step.number}
              </span>
              <h2 className="mt-3 font-semibold text-slate-900">{step.title}</h2>
              <p className="mt-1 text-sm text-slate-600">{step.body}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="card p-6 sm:p-8" aria-labelledby="student-access-title">
        <h2 id="student-access-title" className="text-xl font-bold text-slate-900">
          Student Access
        </h2>

        <div className="mt-4 grid grid-cols-2 rounded-lg bg-slate-100 p-1" role="tablist" aria-label="Login or signup">
          {(["login", "signup"] as const).map((tab) => (
            <button
              key={tab}
              type="button"
              role="tab"
              aria-selected={mode === tab}
              onClick={() => {
                setMode(tab);
                setError(null);
              }}
              className={`rounded-md px-3 py-2 text-sm font-semibold transition ${
                mode === tab ? "bg-white text-slate-900 shadow-sm" : "text-slate-500 hover:text-slate-700"
              }`}
            >
              {tab === "login" ? "Login" : "Sign up"}
            </button>
          ))}
        </div>

        <form className="mt-4 space-y-3" onSubmit={handleSubmit} noValidate>
          {mode === "signup" ? (
            <>
              <div>
                <label className="label" htmlFor="username">
                  Username
                </label>
                <input
                  id="username"
                  className="input"
                  value={username}
                  onChange={(event) => setUsername(event.target.value)}
                  placeholder="e.g. omar_h"
                  autoComplete="username"
                  minLength={3}
                  maxLength={30}
                  required
                />
              </div>
              <div>
                <label className="label" htmlFor="name">
                  Full name
                </label>
                <input
                  id="name"
                  className="input"
                  value={name}
                  onChange={(event) => setName(event.target.value)}
                  autoComplete="name"
                  required
                />
              </div>
              <div>
                <label className="label" htmlFor="major">
                  Major <span className="font-normal text-slate-400">(optional)</span>
                </label>
                <input
                  id="major"
                  className="input"
                  value={major}
                  onChange={(event) => setMajor(event.target.value)}
                  autoComplete="organization-title"
                />
              </div>
            </>
          ) : null}

          {mode === "signup" ? (
            <div>
              <label className="label" htmlFor="email">
                University email
              </label>
              <input
                id="email"
                className="input"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="you@university.edu"
                autoComplete="email"
                required
              />
            </div>
          ) : (
            <div>
              <label className="label" htmlFor="identifier">
                Email or username
              </label>
              <input
                id="identifier"
                className="input"
                type="text"
                value={identifier}
                onChange={(event) => setIdentifier(event.target.value)}
                placeholder="you@university.edu or username"
                autoComplete="username"
                required
              />
            </div>
          )}

          <div>
            <label className="label" htmlFor="password">
              Password
            </label>
            <input
              id="password"
              className="input"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder={mode === "signup" ? "At least 8 characters" : "••••••••"}
              autoComplete={mode === "signup" ? "new-password" : "current-password"}
              required
            />
          </div>

          {error ? (
            <p className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700" role="alert">
              {error}
            </p>
          ) : null}

          <button type="submit" className="btn-primary w-full" disabled={submitting}>
            {submitting ? "Please wait…" : mode === "login" ? "Login" : "Create account"}
          </button>
        </form>

        <div className="my-4 flex items-center gap-3 text-xs text-slate-400">
          <span className="h-px flex-1 bg-slate-200" />
          or
          <span className="h-px flex-1 bg-slate-200" />
        </div>

        <button
          type="button"
          className="btn-secondary w-full"
          onClick={() =>
            toast.push("University email SSO is out of scope for this prototype.", "info")
          }
        >
          Continue with university email
        </button>

        <div className="mt-3 flex items-center justify-between text-sm">
          <button
            type="button"
            disabled
            title="Password reset is out of scope for this prototype"
            className="cursor-not-allowed text-slate-400"
          >
            Forgot password?
          </button>
          <button type="button" className="font-semibold text-brand-700 hover:underline" onClick={handleGuest} disabled={submitting}>
            Quick Demo / Guest Login
          </button>
        </div>
      </section>
    </div>
  );
}
