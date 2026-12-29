/**
 * Shared formatting utilities — pure functions, used across components.
 * Money arrives from the API as decimal strings; format only for display.
 */

/** Format a decimal string/number as Indian Rupees, e.g. ₹14,400.00 */
export function formatInr(value: string | number): string {
  const amount = typeof value === "string" ? Number(value) : value;
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
  }).format(amount);
}

/** Format a plain count with Indian digit grouping. */
export function formatCount(value: number): string {
  return new Intl.NumberFormat("en-IN").format(value);
}
