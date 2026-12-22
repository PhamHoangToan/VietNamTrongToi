import { create } from "zustand";

interface MapState {
  hoveredId: string | null;
  selectedId: string | null;
  province: string | null;
  island: string | null;
  resetTick: number;
  setHovered: (id: string | null) => void;
  setSelected: (id: string | null) => void;
  setProvince: (name: string | null) => void;
  setIsland: (name: string | null) => void;
  resetView: () => void;
}

export const useMapStore = create<MapState>((set) => ({
  hoveredId: null,
  selectedId: null,
  province: null,
  island: null,
  resetTick: 0,
  setHovered: (hoveredId) => set({ hoveredId }),
  setSelected: (selectedId) => set({ selectedId }),
  setProvince: (province) => set({ province }),
  setIsland: (island) => set({ island }),
  // bỏ chọn địa danh và bay camera về toàn cảnh, kể cả khi đang không chọn gì mà chỉ đã kéo/zoom
  resetView: () => set((s) => ({ selectedId: null, resetTick: s.resetTick + 1 })),
}));
