"use client";
import dynamic from "next/dynamic";

const HeroScene = dynamic(() => import("./HeroScene"), {
  ssr: false,
  loading: () => (
    <div role="status" className="grid h-full place-items-center text-vn-deep">
      Đang tải cảnh 3D…
    </div>
  ),
});

export default function HeroCanvas({ interactive = false }: { interactive?: boolean }) {
  return <HeroScene interactive={interactive} />;
}
