import { useCallback, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { api } from "./api";
import Auth from "./Auth";
import Events from "./Events";
import Bookings from "./Bookings";
import "./index.css";

/** Loads a GET endpoint; returns data, a reload function and any error. */
export function useApi(path) {
  const [data, setData] = useState([]);
  const [error, setError] = useState("");
  const load = useCallback(() => api(path).then((d) => { setData(d); setError(""); }, (e) => setError(e.message)), [path]);
  useEffect(() => { load(); }, [load]);
  return [data, load, error];
}

function App() {
  const [session, setSession] = useState(() => localStorage.getItem("token") && { admin: localStorage.getItem("admin") === "true" });
  const [page, setPage] = useState("events");
  if (!session) return <Auth onLogin={setSession} />;
  return (
    <>
      <nav className="flex flex-wrap items-center gap-4 bg-indigo-950 px-6 py-4 text-white">
        <b className="mr-auto text-xl">🎟 Showtime</b>
        <button onClick={() => setPage("events")}>Events</button>
        <button onClick={() => setPage("bookings")}>My Bookings</button>
        <button onClick={() => { localStorage.clear(); setSession(null); setPage("events"); }}>Log out</button>
      </nav>
      <main className="mx-auto max-w-5xl p-4">
        {page === "events" ? <Events admin={session.admin} /> : <Bookings />}
      </main>
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);
