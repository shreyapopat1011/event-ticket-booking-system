import { useState } from "react";
import { api } from "./api";

export default function Auth({ onLogin }) {
  const [isNew, setNew] = useState(false);
  const [error, setError] = useState("");
  async function submit(e) {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.target));
    try {
      if (isNew) await api("/auth/register", { method: "POST", body });
      const res = await api("/auth/login", { method: "POST", body });
      localStorage.setItem("token", res.token);
      localStorage.setItem("admin", res.is_admin);
      onLogin({ admin: res.is_admin });
    } catch (err) { setError(err.message); }
  }
  return (
    <form onSubmit={submit} className="card mx-auto mt-20 max-w-sm space-y-4">
      <h1 className="text-2xl font-bold">{isNew ? "Create account" : "Welcome back"}</h1>
      <input className="input" name="email" type="email" placeholder="Email" required />
      <input className="input" name="password" type="password" placeholder="Password (8+ characters)" minLength="8" required />
      {error && <p role="alert" className="text-red-600">{error}</p>}
      <button className="btn w-full">{isNew ? "Register" : "Log in"}</button>
      <button type="button" className="text-indigo-700" onClick={() => setNew(!isNew)}>
        {isNew ? "I have an account" : "Create an account"}
      </button>
    </form>
  );
}
