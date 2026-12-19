import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** Uppercase, letters and digits only: "mh 02 ab-1234" becomes "MH02AB1234". */
export function formatVehicleNumber(value: string) {
  return value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 11);
}

/** Same rule as VEHICLE_NUMBER_PATTERN in backend/schemas/report.py. */
export function isValidVehicleNumber(value: string) {
  return /^(?:[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{4}|[0-9]{2}BH[0-9]{4}[A-Z]{1,2})$/.test(value);
}

const inr = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  maximumFractionDigits: 0,
});

export function formatINR(amount: number) {
  return inr.format(amount);
}

/** "₹6.5 lakh", the way prices are spoken. Below one lakh the plain amount reads better. */
export function formatLakh(amount: number) {
  if (amount < 100_000) return formatINR(amount);
  const crore = amount >= 10_000_000;
  const value = Number((amount / (crore ? 10_000_000 : 100_000)).toFixed(2));
  const unit = crore ? 'crore' : 'lakh';
  return `₹${value} ${unit}`;
}

/** Reads ISO dates and the day-first dates Indian providers send, such as 03-07-2027 for 3 July. */
export function parseDate(value: string | null) {
  if (!value) return null;
  const parts = /^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})$/.exec(value.trim());
  const date = parts ? new Date(Number(parts[3]), Number(parts[2]) - 1, Number(parts[1])) : new Date(value);
  return Number.isNaN(date.getTime()) ? null : date;
}

/** A date we cannot read is shown as received. */
export function formatDate(value: string | null, lang: 'en' | 'hi' = 'en') {
  if (!value) return lang === 'hi' ? 'पता नहीं' : 'Unknown';
  const date = parseDate(value);
  if (!date) return value;
  return date.toLocaleDateString(`${lang}-IN`, { day: 'numeric', month: 'short', year: 'numeric' });
}
