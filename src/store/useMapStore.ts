import { create } from "zustand";

interface MapState {
  hoveredId: string | null;
  selectedId: string | null;
  province: string | null;
  setHovered: (id: string | null) => void;
  setSelected: (id: string | null) => void;
  setProvince: (name: string | null) => void;
}

export const useMapStore = create<MapState>((set) => ({
  hoveredId: null,
  selectedId: null,
  province: null,
  setHovered: (hoveredId) => set({ hoveredId }),
  setSelected: (selectedId) => set({ selectedId }),
  setProvince: (province) => set({ province }),
}));
