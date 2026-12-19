import { create } from 'zustand';

interface ClearCarStore {
  vehicleNumber: string;
  setVehicleNumber: (vehicleNumber: string) => void;
}

/** Carries the number typed on the landing page over to the check page. */
export const useClearCarStore = create<ClearCarStore>((set) => ({
  vehicleNumber: '',
  setVehicleNumber: (vehicleNumber) => set({ vehicleNumber }),
}));
