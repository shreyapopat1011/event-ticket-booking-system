import { useState } from "react";
import { api, date, money } from "./api";
import { useApi } from "./main";
import { canBook } from "./rules";
import EventForm from "./EventForm";

const FILTERS = [["name", "text", "Name"], ["venue", "text", "Venue"], ["category", "text", "Category"],
  ["date_from", "date", "From"], ["date_to", "date", "To"], ["min_price", "number", "Min ₹"], ["max_price", "number", "Max ₹"]];

export default function Events({ admin }) {
  const [filters, setFilters] = useState({});
  const [editing, setEditing] = useState(null);
  const [message, setMessage] = useState("");
  const query = new URLSearchParams(Object.entries(filters).filter(([, v]) => v)
    .map(([k, v]) => [k, k.endsWith("price") ? Math.round(v * 100) : v]));
  const [events, reload, error] = useApi("/events/search?" + query);

  async function act(path, options, done) {
    try { await api(path, options); setMessage(done); reload(); }
    catch (err) { setMessage(err.message); }
  }
  const submit = (e, run) => { e.preventDefault(); run(Number(new FormData(e.target).get("n"))); };

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-2 md:grid-cols-4">
        {FILTERS.map(([key, type, label]) => (
          <label key={key} className="text-sm">{label}
            <input className="input" type={type} min="0" onChange={(e) => setFilters({ ...filters, [key]: e.target.value })} />
          </label>
        ))}
      </div>
      {admin && <button className="btn" onClick={() => setEditing({})}>+ New event</button>}
      {editing && <EventForm key={editing.id ?? "new"} event={editing} onClose={() => { setEditing(null); reload(); }} />}
      <p role="status" className="text-indigo-700">{error || message}</p>
      {!events.length && !error && <p>No upcoming events found.</p>}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {events.map((ev) => (
          <article key={ev.id} className="card space-y-2">
            <span className="text-xs font-semibold uppercase text-indigo-600">{ev.category}</span>
            <h2 className="text-lg font-bold">{ev.name}</h2>
            <p className="text-sm text-slate-500">{ev.venue} · {date(ev.starts_at)}</p>
            <p>{money(ev.price_cents)} · {ev.seats ? `${ev.seats} seats left` : "Sold out"}</p>
            <form className="flex gap-2" onSubmit={(e) => submit(e, (n) =>
              act(`/events/${ev.id}/book`, { method: "POST", body: { tickets: n } }, "Booked!"))}>
              <input className="input" name="n" type="number" min="1" max={ev.seats} defaultValue="1" aria-label="Tickets" />
              <button className="btn" disabled={!canBook(ev)}>Book</button>
            </form>
            {admin && <>
              <form className="flex gap-2" onSubmit={(e) => submit(e, (n) =>
                act(`/events/${ev.id}/add-seats`, { method: "POST", body: { seats: n } }, "Seats added"))}>
                <input className="input" name="n" type="number" min="1" placeholder="Seats" required />
                <button className="btn">Add</button>
              </form>
              <button className="mr-4 text-indigo-700" onClick={() => setEditing(ev)}>Edit</button>
              <button className="text-red-600" onClick={() => confirm(`Delete ${ev.name}?`) &&
                act(`/events/${ev.id}`, { method: "DELETE" }, "Event deleted")}>Delete</button>
            </>}
          </article>
        ))}
      </div>
    </div>
  );
}
