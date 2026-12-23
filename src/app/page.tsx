import Link from "next/link";

const members = [
  { id: "GV115", name: "Kim Ngân" },
  { id: "GV362", name: "Trường Giang" },
  { id: "GV1478", name: "Hoàng Toàn" },
  { id: "GV1368", name: "Chí Khang" },
];

export default function Home() {
  return (
    <main className="home-hero relative h-dvh w-full overflow-hidden">
      <div className="hero-bg absolute inset-0" role="img" aria-label="TP.HCM sau sáp nhập 2025: đô thị TP.HCM, khu công nghiệp Bình Dương và cảng biển Bà Rịa – Vũng Tàu" />
      <div className="absolute inset-0 bg-gradient-to-b from-vn-deep/70 via-vn-deep/10 to-vn-deep/70" />
      <div className="pointer-events-none absolute inset-x-0 top-10 z-10 px-6 text-center text-vn-cream drop-shadow-[0_2px_6px_rgba(0,0,0,0.6)] md:top-16">
        <h1 className="text-4xl font-bold tracking-wide md:text-6xl">MỘT VÒNG SÀI GÒN</h1>
        <p className="mt-2 text-lg font-bold tracking-wide md:text-2xl">TP. Hồ Chí Minh</p>
        <p className="mt-3 text-base font-medium md:text-xl">Một hành trình – Ngàn sắc màu – Vạn niềm tự hào</p>
        <section aria-label="Thành viên nhóm" className="mx-auto mt-6 max-w-3xl rounded-xl border border-vn-gold/40 bg-vn-deep/60 px-4 py-3 md:mt-8 md:px-6 md:py-4">
          <p className="text-sm font-bold uppercase tracking-[0.2em] text-vn-gold md:text-base">Nhóm: Thiếu nữ</p>
          <ul className="mt-2 grid grid-cols-2 gap-x-4 gap-y-2 md:grid-cols-4">
            {members.map((m) => (
              <li key={m.id} className="leading-tight">
                <span className="block text-xs font-semibold text-vn-gold/90">{m.id}</span>
                <span className="block text-sm font-medium md:text-base">{m.name}</span>
              </li>
            ))}
          </ul>
        </section>
      </div>
      <Link
        href="/space"
        className="absolute bottom-12 left-1/2 z-10 -translate-x-1/2 whitespace-nowrap rounded bg-vn-gold px-6 py-3 text-sm font-bold text-vn-deep shadow-lg hover:bg-vn-gold/90"
      >
        BẮT ĐẦU HÀNH TRÌNH
      </Link>
    </main>
  );
}
