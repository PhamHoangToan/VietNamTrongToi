import { create } from "zustand";

interface MapState {
  hoveredId: string | null;
  selectedId: string | null;
  province: string | null;
  resetTick: number;
  /** Người dùng đã tắt sa bàn 3D của Côn Đảo trên bản đồ; tự bật lại khi chọn địa danh khác rồi chọn lại. */
  saBanHidden: boolean;
  setSaBanHidden: (hidden: boolean) => void;
  setHovered: (id: string | null) => void;
  setSelected: (id: string | null) => void;
  setProvince: (name: string | null) => void;
  resetView: () => void;
}

export const useMapStore = create<MapState>((set) => ({
  hoveredId: null,
  selectedId: null,
  province: null,
  resetTick: 0,
  saBanHidden: false,
  setSaBanHidden: (saBanHidden) => set({ saBanHidden }),
  setHovered: (hoveredId) => set({ hoveredId }),
  setSelected: (selectedId) => set((s) => ({ selectedId, saBanHidden: selectedId === s.selectedId ? s.saBanHidden : false })),
  setProvince: (province) => set({ province }),
  // bỏ chọn địa danh và bay camera về toàn cảnh, kể cả khi đang không chọn gì mà chỉ đã kéo/zoom
  resetView: () => set((s) => ({ selectedId: null, saBanHidden: false, resetTick: s.resetTick + 1 })),
}));
