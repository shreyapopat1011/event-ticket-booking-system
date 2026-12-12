import { useState } from "react";
import { api, date, money } from "./api";
import { useApi } from "./main";
import { canCancel } from "./rules";

export default function Bookings() {
  const [bookings, reload, error] = useApi("/bookings/me");
  const [failure, setFailure] = useState("");
  const cancel = (id) => api(`/bookings/${id}/cancel`, { method: "POST" }).then(reload, (e) => setFailure(e.message));
  return (
    <div className="space-y-3">
      <h1 className="text-2xl font-bold">My Bookings</h1>
      <p role="alert" className="text-red-600">{error || failure}</p>
      {!bookings.length && !error && <p>No bookings yet.</p>}
      {bookings.map((b) => (
        <article key={b.id} className="card flex flex-wrap items-center gap-3">
          <div className="mr-auto">
            <h2 className="font-bold">{b.event_name}</h2>
            <p className="text-sm text-slate-500">{date(b.starts_at)} · {b.tickets} tickets · {money(b.total_cents)} · {b.status}</p>
            <p className="text-xs text-slate-400">Booked {date(b.booked_at)}</p>
          </div>
          {canCancel(b) && <button className="btn" onClick={() => cancel(b.id)}>Cancel</button>}
        </article>
      ))}
    </div>
  );
}
