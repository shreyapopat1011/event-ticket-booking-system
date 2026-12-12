const upcoming = (item) => new Date(item.starts_at) > new Date();
export const canBook = (event) => event.seats > 0 && upcoming(event);
export const canCancel = (booking) => booking.status === "confirmed" && upcoming(booking);
