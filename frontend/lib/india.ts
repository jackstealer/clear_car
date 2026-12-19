/** State and union territory codes used on number plates, old codes included. */
const STATES: Record<string, string> = {
  AN: 'Andaman and Nicobar Islands', AP: 'Andhra Pradesh', AR: 'Arunachal Pradesh', AS: 'Assam', BR: 'Bihar',
  CG: 'Chhattisgarh', CH: 'Chandigarh', DD: 'Dadra and Nagar Haveli and Daman and Diu',
  DN: 'Dadra and Nagar Haveli and Daman and Diu', DL: 'Delhi', GA: 'Goa', GJ: 'Gujarat', HP: 'Himachal Pradesh',
  HR: 'Haryana', JH: 'Jharkhand', JK: 'Jammu and Kashmir', KA: 'Karnataka', KL: 'Kerala', LA: 'Ladakh',
  LD: 'Lakshadweep', MH: 'Maharashtra', ML: 'Meghalaya', MN: 'Manipur', MP: 'Madhya Pradesh', MZ: 'Mizoram',
  NL: 'Nagaland', OD: 'Odisha', OR: 'Odisha', PB: 'Punjab', PY: 'Puducherry', RJ: 'Rajasthan', SK: 'Sikkim',
  TG: 'Telangana', TS: 'Telangana', TN: 'Tamil Nadu', TR: 'Tripura', UA: 'Uttarakhand', UK: 'Uttarakhand',
  UP: 'Uttar Pradesh', WB: 'West Bengal',
};

export const STATE_NAMES = [...new Set(Object.values(STATES))].sort();

/** States with districts in the National Capital Region, where old cars are restricted. */
export const NCR_STATES = ['Delhi', 'Haryana', 'Uttar Pradesh', 'Rajasthan'];

export function isBharatSeries(plate: string) {
  return /^\d{2}BH/.test(plate);
}

/** The state a plate was issued in, or null for a BH plate or an unknown code. */
export function stateOf(plate: string) {
  return STATES[plate.slice(0, 2)] ?? null;
}
