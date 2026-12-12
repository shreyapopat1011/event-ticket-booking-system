import { expect, test } from "vitest";
import { canBook, canCancel } from "./rules";

const later = new Date(Date.now() + 1e7).toISOString();
const past = "2000-01-01T00:00:00Z";

test("booking needs seats and a future start", () => {
  expect(canBook({ seats: 1, starts_at: later })).toBe(true);
  expect(canBook({ seats: 0, starts_at: later })).toBe(false);
  expect(canBook({ seats: 5, starts_at: past })).toBe(false);
});
test("only confirmed future bookings can be cancelled", () => {
  expect(canCancel({ status: "confirmed", starts_at: later })).toBe(true);
  expect(canCancel({ status: "cancelled", starts_at: later })).toBe(false);
  expect(canCancel({ status: "confirmed", starts_at: past })).toBe(false);
});
