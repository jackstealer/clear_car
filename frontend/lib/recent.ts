import { useSyncExternalStore } from 'react';

/** Reports opened on this device. They stay in this browser and are never sent anywhere. */
export interface RecentReport {
  id: string;
  number: string;
  name: string;
  grade: string;
}

const KEY = 'clearcar-recent';
const MAX = 6;
const CHANGED = 'clearcar-recent-changed';

function read() {
  try {
    return localStorage.getItem(KEY) ?? '[]';
  } catch {
    return '[]'; // storage can be blocked
  }
}

function parse(raw: string): RecentReport[] {
  try {
    const list = JSON.parse(raw);
    return Array.isArray(list) ? list : [];
  } catch {
    return [];
  }
}

function write(list: RecentReport[]) {
  try {
    localStorage.setItem(KEY, JSON.stringify(list));
    window.dispatchEvent(new Event(CHANGED));
  } catch {
    // Not being able to remember a report must not break showing it
  }
}

export function rememberReport(report: RecentReport) {
  write([report, ...parse(read()).filter((item) => item.id !== report.id)].slice(0, MAX));
}

export function forgetReports() {
  write([]);
}

function subscribe(onChange: () => void) {
  window.addEventListener(CHANGED, onChange);
  window.addEventListener('storage', onChange);
  return () => {
    window.removeEventListener(CHANGED, onChange);
    window.removeEventListener('storage', onChange);
  };
}

export function useRecentReports() {
  return parse(useSyncExternalStore(subscribe, read, () => '[]'));
}
