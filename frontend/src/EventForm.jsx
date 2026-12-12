import { useState } from "react";
import { api } from "./api";

const local = (iso) => iso && new Date(new Date(iso) - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16);

export default function EventForm({ event, onClose }) {
  const [error, setError] = useState("");
  const fields = [["code", "text", event.code], ["name", "text", event.name], ["venue", "text", event.venue],
    ["category", "text", event.category], ["starts_at", "datetime-local", local(event.starts_at)],
    ["price", "number", event.id && event.price_cents / 100], ["seats", "number", event.seats]];
  async function save(e) {
    e.preventDefault();
    const { price, ...v } = Object.fromEntries(new FormData(e.target));
    const body = { ...v, seats: Number(v.seats), price_cents: Math.round(price * 100), starts_at: new Date(v.starts_at).toISOString() };
    try {
      await api(event.id ? `/events/${event.id}` : "/events", { method: event.id ? "PUT" : "POST", body });
      onClose();
    } catch (err) { setError(err.message); }
  }
  return (
    <form onSubmit={save} className="card grid gap-3 sm:grid-cols-2">
      {fields.map(([name, type, value]) => (
        <label key={name} className="text-sm capitalize">{name.replace("_", " ")}
          <input className="input" name={name} type={type} defaultValue={value} min="0" step={name === "price" ? "0.01" : undefined} required />
        </label>
      ))}
      <p role="alert" className="text-red-600">{error}</p>
      <button className="btn">Save</button>
      <button type="button" onClick={onClose}>Cancel</button>
    </form>
  );
}
