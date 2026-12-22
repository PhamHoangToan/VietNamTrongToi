"use client";
import dynamic from "next/dynamic";

const FlagScene = dynamic(() => import("./FlagScene"), {
  ssr: false,
  loading: () => (
    <div role="status" className="grid h-full place-items-center text-vn-cream">
      Đang tải quốc kỳ…
    </div>
  ),
});

export default function FlagCanvas() {
  return <FlagScene />;
}
