import { Link } from "react-router-dom";

const steps = [
  { number: 1, title: "Connect", body: "Create a profile with your skills, availability, and what motivates you." },
  { number: 2, title: "Share", body: "Post your project and the specific roles your team still needs." },
  { number: 3, title: "Get Matched", body: "See explainable match scores and find the teammates who fit." },
];

export default function Landing() {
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
        <p className="mt-1 text-sm text-slate-600">
          The login and signup form will be wired in Phase 4.
        </p>
        <div className="mt-6 space-y-3">
          <div>
            <label className="label" htmlFor="email">
              University email
            </label>
            <input id="email" className="input" type="email" placeholder="you@university.edu" disabled />
          </div>
          <div>
            <label className="label" htmlFor="password">
              Password
            </label>
            <input id="password" className="input" type="password" placeholder="••••••••" disabled />
          </div>
          <button type="button" className="btn-primary w-full" disabled>
            Continue
          </button>
          <Link to="/projects" className="btn-secondary w-full">
            Quick Demo / Guest Login
          </Link>
        </div>
      </section>
    </div>
  );
}
