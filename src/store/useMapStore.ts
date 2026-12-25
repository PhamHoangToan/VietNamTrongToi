import { create } from "zustand";

/** Nhiều địa danh nằm sát nhau trên màn hình: bấm vào đó thì sa bàn thu nhỏ của chúng xếp vòng quanh để chọn. x, y: tọa độ điểm bấm (px). */
export interface PinCluster {
  ids: string[];
  x: number;
  y: number;
}

interface MapState {
  cluster: PinCluster | null;
  setCluster: (cluster: PinCluster | null) => void;
  hoveredId: string | null;
  selectedId: string | null;
  province: string | null;
  resetTick: number;
  /** Người dùng đã tắt sa bàn 3D trên bản đồ; tự bật lại khi chọn địa danh khác rồi chọn lại. */
  saBanHidden: boolean;
  setSaBanHidden: (hidden: boolean) => void;
  setHovered: (id: string | null) => void;
  setSelected: (id: string | null) => void;
  setProvince: (name: string | null) => void;
  resetView: () => void;
}

export const useMapStore = create<MapState>((set) => ({
  cluster: null,
  setCluster: (cluster) => set(cluster ? { cluster, selectedId: null } : { cluster }),
  hoveredId: null,
  selectedId: null,
  province: null,
  resetTick: 0,
  saBanHidden: false,
  setSaBanHidden: (saBanHidden) => set({ saBanHidden }),
  setHovered: (hoveredId) => set({ hoveredId }),
  setSelected: (selectedId) => set((s) => ({ cluster: null, selectedId, saBanHidden: selectedId === s.selectedId ? s.saBanHidden : false })),
  setProvince: (province) => set({ province }),
  // bỏ chọn địa danh và bay camera về toàn cảnh, kể cả khi đang không chọn gì mà chỉ đã kéo/zoom
  resetView: () => set((s) => ({ cluster: null, selectedId: null, saBanHidden: false, resetTick: s.resetTick + 1 })),
}));
