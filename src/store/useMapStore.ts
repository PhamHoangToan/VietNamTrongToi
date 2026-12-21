import { create } from "zustand";

interface MapState {
  hoveredId: string | null;
  selectedId: string | null;
  setHovered: (id: string | null) => void;
  setSelected: (id: string | null) => void;
}

export const useMapStore = create<MapState>((set) => ({
  hoveredId: null,
  selectedId: null,
  setHovered: (hoveredId) => set({ hoveredId }),
  setSelected: (selectedId) => set({ selectedId }),
}));
