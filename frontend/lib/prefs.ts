import { useSyncExternalStore } from 'react';

const CHANGED = 'clearcar-prefs-changed';

function save(key: string, value: string) {
  try {
    localStorage.setItem(key, value);
  } catch {
    // Storage can be blocked: the choice then lasts until the page is closed
  }
  window.dispatchEvent(new Event(CHANGED));
}

export function setMotion(on: boolean) {
  document.documentElement.dataset.motion = on ? 'on' : 'off';
  save('clearcar-animation', on ? 'on' : 'off');
}

function subscribe(onChange: () => void) {
  window.addEventListener(CHANGED, onChange);
  return () => window.removeEventListener(CHANGED, onChange);
}

export function useMotion() {
  return useSyncExternalStore(subscribe, () => document.documentElement.dataset.motion === 'on', () => true);
}
