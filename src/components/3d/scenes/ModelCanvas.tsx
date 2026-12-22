"use client";
import dynamic from "next/dynamic";
import { useEffect, useRef, useState } from "react";

const loadViewer = () => import("./ModelViewer");
const ModelViewer = dynamic(loadViewer, {
  ssr: false,
  loading: () => <div role="status" className="grid h-72 place-items-center text-sm text-vn-cream/60">Đang tải mô hình…</div>,
});

// Chỉ dựng canvas WebGL khi khung nằm gần vùng nhìn thấy; rời đi thì gỡ để giải phóng GPU
// (trình duyệt giới hạn số WebGL context, và 5 canvas cùng chạy rất nặng trên điện thoại).
export default function ModelCanvas(props: { url: string; label: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const [visible, setVisible] = useState(false);
  // Tải sẵn mã trình xem 3D ngay khi trang mở, để lúc cuộn tới chỉ còn chờ tệp mô hình.
  useEffect(() => {
    void loadViewer();
  }, []);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const io = new IntersectionObserver(([e]) => setVisible(e.isIntersecting), { rootMargin: "900px" });
    io.observe(el);
    return () => io.disconnect();
  }, []);
  return (
    <div ref={ref} className="h-72 w-full">
      {visible ? (
        <ModelViewer {...props} />
      ) : (
        <div role="img" aria-label={props.label} className="grid h-72 place-items-center rounded bg-vn-ocean/40 text-sm text-vn-cream/60">
          Mô hình 3D sẽ hiện khi cuộn tới
        </div>
      )}
    </div>
  );
}
