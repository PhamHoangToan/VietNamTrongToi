"use client";
import * as THREE from "three";
import { Canvas } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import { useRef, useState } from "react";
import CameraRig from "@/components/3d/camera/CameraRig";
import CameraController from "@/components/3d/camera/CameraController";
import LocationPanel from "@/components/ui/LocationPanel";
import Clouds from "@/components/3d/effects/Clouds";
import VietnamMap from "@/components/3d/maps/VietnamMap";
import LandmarkMarkers from "@/components/3d/maps/LandmarkMarkers";
import IslandMeshes from "@/components/3d/maps/IslandMeshes";
import ProvinceBorders from "@/components/3d/maps/ProvinceBorders";
import { useMapStore } from "@/store/useMapStore";
import ArchipelagoMarkers, { ARCHIPELAGO_LABELS, LabelProjector } from "@/components/3d/maps/ArchipelagoMarkers";

// Hằng số ngoài component để R3F không áp lại vị trí camera mỗi lần render.
const CAMERA = { fov: 45, position: [0, 14, 20] as [number, number, number] };

function hasWebGL() {
  try {
    return !!document.createElement("canvas").getContext("webgl2");
  } catch {
    return false;
  }
}

// Bản đồ: kéo trái = di chuyển, kéo phải = xoay; cảm ứng: một ngón di chuyển, hai ngón thu phóng/xoay.
const MAP_CONTROLS = {
  mouseButtons: { LEFT: THREE.MOUSE.PAN, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.ROTATE },
  touches: { ONE: THREE.TOUCH.PAN, TWO: THREE.TOUCH.DOLLY_ROTATE },
};

export default function HeroScene({ interactive = false }: { interactive?: boolean }) {
  const [mapStatus, setMapStatus] = useState<"loading" | "ready" | "missing">("loading");
  const [webgl] = useState(hasWebGL);
  const labels = useRef<(HTMLElement | null)[]>([]);
  const province = useMapStore((s) => s.province);
  const island = useMapStore((s) => s.island);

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
        <color attach="background" args={["#bfeaf0"]} />
        <fog attach="fog" args={["#bfeaf0", 18, 45]} />
        <ambientLight intensity={0.85} />
        <directionalLight position={[6, 10, 4]} intensity={1.7} />
        {/* Mặt biển */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]}>
          <planeGeometry args={[80, 80]} />
          <meshStandardMaterial color="#0a4f66" roughness={0.6} />
        </mesh>
        <VietnamMap onStatus={setMapStatus} />
        <ArchipelagoMarkers interactive={interactive} />
        <IslandMeshes />
        <ProvinceBorders ready={mapStatus === "ready"} interactive={interactive} />
        <LandmarkMarkers ready={mapStatus === "ready"} interactive={interactive} />
        <LabelProjector labels={labels} />
        <Clouds />
        <CameraRig />
        {interactive && <CameraController />}
        <OrbitControls makeDefault target={[0, 0, -1.2]} enablePan={interactive} zoomToCursor={interactive} screenSpacePanning={false} {...(interactive ? MAP_CONTROLS : {})} minDistance={interactive ? 0.4 : 3} maxDistance={25} maxPolarAngle={Math.PI / 2.1} />
      </Canvas>
      {interactive && <LocationPanel />}
      {interactive && (
        <button
          type="button"
          onClick={() => useMapStore.getState().resetView()}
          className="absolute bottom-4 right-4 z-10 rounded bg-vn-gold px-4 py-2 text-sm font-bold text-vn-deep shadow-lg hover:bg-vn-gold/90"
        >
          Về toàn cảnh
        </button>
      )}
      {ARCHIPELAGO_LABELS.map((l, i) => (
        <span
          key={l.text}
          ref={(el) => {
            labels.current[i] = el;
          }}
          className="pointer-events-none invisible absolute left-0 top-0 whitespace-nowrap rounded bg-vn-deep/80 px-2 py-1 text-xs font-medium text-vn-cream"
        >
          {l.text}
        </span>
      ))}
      {interactive && island && (
        <p role="status" className="pointer-events-none absolute left-1/2 top-24 z-10 -translate-x-1/2 rounded bg-vn-deep/90 px-3 py-1.5 text-sm font-medium text-vn-gold md:top-20">
          {island}
        </p>
      )}
      {interactive && province && !island && (
        <p role="status" className="pointer-events-none absolute left-1/2 top-24 -translate-x-1/2 rounded bg-vn-deep/90 px-3 py-1.5 text-sm font-medium text-vn-gold md:top-20">
          {province}
        </p>
      )}
      <p className="pointer-events-none absolute bottom-3 left-3 max-w-xs rounded bg-vn-deep/80 px-3 py-2 text-[11px] leading-snug text-vn-cream/90">
        Nguồn dữ liệu: ranh giới đất liền và 34 tỉnh, thành phố HDX/FAO (CC BY-IGO; danh sách theo Nghị quyết 202/2025/QH15); độ cao Copernicus DEM; Hoàng Sa: 36 điểm chính thức của Cổng TTĐT TP Đà Nẵng; đảo, đá, bãi Hoàng Sa và Trường Sa còn lại: © OpenStreetMap contributors (ODbL), chưa xác minh, không khẳng định đầy đủ; tọa độ địa danh đối chiếu Wikidata/OSM, chưa đối chiếu UNESCO. Hình đảo Hoàng Sa (6) và Trường Sa (12) lấy từ đa giác trong gói HDX, phóng to 24 lần quanh tâm để nhìn thấy, không đúng tỉ lệ; gói chưa đầy đủ. Chấm nhỏ: di chuột để xem tên (tên tiếng Việt lấy từ OSM, nhiều điểm chưa có); chưa đối chiếu nguồn chính thức cho Trường Sa. Ranh giới hành chính, không phải ranh giới biển.
      </p>
      {mapStatus === "missing" && (
        <p role="status" className="pointer-events-none absolute bottom-6 left-1/2 -translate-x-1/2 rounded bg-vn-deep/80 px-4 py-2 text-sm text-vn-cream">
          Dữ liệu bản đồ chưa được nạp (xem docs, mục dữ liệu còn thiếu). Chưa hiển thị hình dáng Việt Nam.
        </p>
      )}
    </>
  );
}
