"use client";
import dynamic from "next/dynamic";

const ModelViewer = dynamic(() => import("./ModelViewer"), {
  ssr: false,
  loading: () => <div role="status" className="grid h-72 place-items-center text-sm text-vn-cream/60">Đang tải mô hình…</div>,
});

export default function ModelCanvas(props: { url: string; label: string }) {
  return <ModelViewer {...props} />;
}
