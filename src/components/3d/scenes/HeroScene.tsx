"use client";
import * as THREE from "three";
import { Canvas } from "@react-three/fiber";
import { OrbitControls, useProgress } from "@react-three/drei";
import { useState } from "react";
import CameraRig from "@/components/3d/camera/CameraRig";
import CameraController from "@/components/3d/camera/CameraController";
import LocationPanel from "@/components/ui/LocationPanel";
import Clouds from "@/components/3d/effects/Clouds";
import CityMap from "@/components/3d/maps/CityMap";
import SaBan, { ClusterSaBan, SA_BAN } from "@/components/3d/maps/SaBan";
import LandmarkMarkers from "@/components/3d/maps/LandmarkMarkers";
import ProvinceBorders from "@/components/3d/maps/ProvinceBorders";
import { useMapStore } from "@/store/useMapStore";
import { brand, scene } from "@/lib/theme";

const SOURCE_NOTE =
  "Nguồn dữ liệu: ranh giới TP. Hồ Chí Minh và 168 đơn vị hành chính cấp xã sau sáp nhập (gồm TP.HCM, Bình Dương, Bà Rịa - Vũng Tàu cũ; theo Nghị quyết 202/2025/QH15) lấy từ HDX/FAO (CC BY-IGO, cập nhật 18/12/2026); độ cao Copernicus DEM, phóng đại khoảng 14 lần để nhìn thấy; địa danh đối chiếu Wikidata/OSM, chưa đối chiếu UNESCO. Ranh giới hành chính, không phải ranh giới biển. Diện tích trong dữ liệu 6.747 km², nguồn báo chí ghi khoảng 6.772 km² (chưa đối chiếu văn bản gốc).";

// Hằng số ngoài component để R3F không áp lại vị trí camera mỗi lần render.
const CAMERA = { fov: 45, position: [0, 14, 20] as [number, number, number] };

function hasWebGL() {
  try {
    return !!document.createElement("canvas").getContext("webgl2");
  } catch {
    return false;
  }
}

// Bản đồ: kéo trái = xoay, kéo phải (hoặc giữ Shift/Ctrl/Cmd + kéo trái, hợp với bàn di chuột) = di chuyển;
// cảm ứng: một ngón xoay, hai ngón thu phóng và di chuyển.
const MAP_CONTROLS = {
  mouseButtons: { LEFT: THREE.MOUSE.ROTATE, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.PAN },
  touches: { ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.DOLLY_PAN },
};

export default function HeroScene({ interactive = false }: { interactive?: boolean }) {
  const [mapStatus, setMapStatus] = useState<"loading" | "ready" | "missing">("loading");
  const [webgl] = useState(hasWebGL);
  const province = useMapStore((s) => s.province);
  const { active: loading, progress } = useProgress(); // mô hình sa bàn nặng 7–11 MB: báo đang tải để người xem không tưởng là lỗi
  const panelOpen = useMapStore((s) => !!s.selectedId);
  const hasSaBan = useMapStore((s) => !!s.selectedId && s.selectedId in SA_BAN);
  const saBanHidden = useMapStore((s) => s.saBanHidden);

  if (!webgl) {
    return (
      <div role="status" className="grid h-full place-items-center p-6 text-center text-vn-cream/80">
        Thiết bị hoặc trình duyệt này không hỗ trợ WebGL nên không hiển thị được cảnh 3D.
      </div>
    );
  }

  return (
    <>
      <Canvas dpr={[1, 1.5]} camera={CAMERA}>
        <color attach="background" args={[brand.sky]} />
        <fog attach="fog" args={[brand.sky, 18, 45]} />
        <ambientLight intensity={0.85} />
        <directionalLight position={[6, 10, 4]} intensity={1.7} />
        {/* Mặt biển */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]}>
          <planeGeometry args={[80, 80]} />
          <meshStandardMaterial color={scene.sea} roughness={0.6} />
        </mesh>
        <CityMap onStatus={setMapStatus} />
        <ProvinceBorders ready={mapStatus === "ready"} interactive={interactive} />
        <LandmarkMarkers ready={mapStatus === "ready"} interactive={interactive} />
        {interactive && <SaBan ready={mapStatus === "ready"} />}
        {interactive && <ClusterSaBan ready={mapStatus === "ready"} />}
        <Clouds />
        <CameraRig />
        {interactive && <CameraController />}
        <OrbitControls makeDefault target={[0, 0, 0]} enablePan={interactive} zoomToCursor={interactive} screenSpacePanning={false} {...(interactive ? MAP_CONTROLS : {})} minDistance={interactive ? 0.4 : 3} maxDistance={25} maxPolarAngle={Math.PI / 2.1} />
      </Canvas>
      {interactive && <LocationPanel />}
      {interactive && (
        <button
          type="button"
          onClick={() => useMapStore.getState().resetView()}
          className={`absolute right-4 z-30 rounded bg-vn-gold px-4 py-2 text-sm font-bold text-vn-deep shadow-lg hover:bg-vn-gold/90 md:bottom-4 ${panelOpen ? "bottom-[calc(32vh+0.75rem)]" : "bottom-3"}`}
        >
          Về toàn cảnh
        </button>
      )}
      {interactive && hasSaBan && mapStatus === "ready" && (
        <button
          type="button"
          onClick={() => useMapStore.getState().setSaBanHidden(!saBanHidden)}
          aria-label={saBanHidden ? "Hiện mô hình 3D sa bàn" : "Tắt mô hình 3D sa bàn"}
          className={`absolute left-1/2 z-30 flex -translate-x-1/2 items-center gap-2 rounded-full bg-vn-deep/90 px-4 py-2 text-sm font-medium text-vn-cream shadow-lg hover:bg-vn-deep md:bottom-4 ${panelOpen ? "bottom-[calc(32vh+4rem)]" : "bottom-16"}`}
        >
          {saBanHidden ? (
            "Hiện sa bàn 3D"
          ) : (
            <>
              <span aria-hidden="true" className="text-lg leading-none">✕</span> {loading ? `Đang tải sa bàn 3D… ${Math.round(progress)}% · bấm để hủy` : "Tắt sa bàn 3D"}
            </>
          )}
        </button>
      )}
      {interactive && province && (
        <p role="status" className="pointer-events-none absolute left-1/2 top-60 -translate-x-1/2 rounded bg-vn-deep/90 px-3 py-1.5 text-sm font-medium text-vn-gold md:top-20">
          {province}
        </p>
      )}
      <p className="pointer-events-none absolute bottom-3 left-3 hidden max-w-xs rounded bg-vn-deep/80 px-3 py-2 text-[11px] leading-snug text-vn-cream/90 md:block">
        {SOURCE_NOTE}
      </p>
      {/* Điện thoại: thu gọn ghi chú nguồn để không đè nút; ẩn khi bảng thông tin đang mở (xem đủ ở trang Nguồn). */}
      {!panelOpen && (
        <details className="absolute bottom-3 left-3 z-10 max-w-[calc(100%-9.5rem)] rounded bg-vn-deep/90 px-3 py-2 text-[11px] leading-snug text-vn-cream/90 md:hidden">
          <summary className="cursor-pointer font-medium text-vn-gold">Nguồn dữ liệu</summary>
          <p className="mt-1 max-h-[40vh] overflow-y-auto">{SOURCE_NOTE}</p>
        </details>
      )}
      {mapStatus === "missing" && (
        <p role="status" className="pointer-events-none absolute bottom-6 left-1/2 -translate-x-1/2 rounded bg-vn-deep/80 px-4 py-2 text-sm text-vn-cream">
          Dữ liệu bản đồ chưa được nạp (xem docs, mục dữ liệu còn thiếu). Chưa hiển thị hình dáng TP. Hồ Chí Minh.
        </p>
      )}
    </>
  );
}
