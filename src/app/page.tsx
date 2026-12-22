import Link from "next/link";
import FlagCanvas from "@/components/3d/scenes/FlagCanvas";

export default function Home() {
  return (
    <main className="relative h-dvh w-full overflow-hidden">
      <div className="absolute inset-0 bg-[#da251d]">
        <FlagCanvas />
      </div>
      <div className="pointer-events-none absolute inset-x-0 top-16 z-10 px-6 text-center text-vn-cream drop-shadow-[0_2px_6px_rgba(0,0,0,0.6)] md:top-20">
        <h1 className="text-4xl font-bold tracking-wide md:text-6xl">VIỆT NAM TRONG TÔI</h1>
        <p className="mt-2 text-lg font-bold tracking-wide md:text-2xl">TP. Hồ Chí Minh</p>
        <p className="mt-3 text-base font-medium md:text-xl">Một hành trình – Ngàn sắc màu – Vạn niềm tự hào</p>
      </div>
      <Link
        href="/space"
        className="absolute bottom-12 left-1/2 z-10 -translate-x-1/2 rounded bg-vn-gold px-6 py-3 text-sm font-bold text-vn-deep shadow-lg hover:bg-vn-gold/90"
      >
        BẮT ĐẦU HÀNH TRÌNH
      </Link>
    </main>
  );
}
