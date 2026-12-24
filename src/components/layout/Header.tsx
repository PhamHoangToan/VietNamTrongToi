"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import AudioToggle from "@/components/ui/AudioToggle";

const links = [
  { href: "/space", label: "Không gian" },
  { href: "/culture", label: "Văn hóa" },
  { href: "/history", label: "Lịch sử" },
  { href: "/future", label: "Tương lai" },
  { href: "/experience", label: "Trải nghiệm" },
  { href: "/credits", label: "Nguồn" },
];

export default function Header() {
  const pathname = usePathname();
  const [hidden, setHidden] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const lastY = useRef(0);
  const navRef = useRef<HTMLElement>(null);

  // Điện thoại: đưa mục đang xem vào giữa thanh menu cuộn ngang.
  useEffect(() => {
    const el = navRef.current?.querySelector<HTMLElement>('[aria-current="page"]');
    el?.scrollIntoView({ inline: "center", block: "nearest", behavior: "smooth" });
  }, [pathname]);

  // Ẩn khi cuộn xuống, hiện lại khi cuộn lên; rAF để không giật.
  useEffect(() => {
    let raf = 0;
    const onScroll = () => {
      if (raf) return;
      raf = requestAnimationFrame(() => {
        raf = 0;
        const y = window.scrollY;
        setScrolled(y > 8);
        if (Math.abs(y - lastY.current) > 6) {
          setHidden(y > lastY.current && y > 120);
          lastY.current = y;
        }
      });
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      window.removeEventListener("scroll", onScroll);
      if (raf) cancelAnimationFrame(raf);
    };
  }, []);

  return (
    <header
      style={{ perspective: "800px" }}
      className={`fixed inset-x-0 top-0 z-20 flex flex-wrap items-center justify-between gap-x-4 gap-y-1 md:flex-nowrap px-4 backdrop-blur-md transition-[transform,padding,background-color,box-shadow] duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] motion-reduce:transition-none md:px-8 ${
        scrolled ? "bg-vn-deep/85 pb-2 pt-[calc(env(safe-area-inset-top)+0.5rem)] shadow-lg shadow-black/30" : "bg-vn-deep/60 pb-3 pt-[calc(env(safe-area-inset-top)+0.75rem)]"
      } ${hidden ? "-translate-y-full" : "translate-y-0"}`}
    >
      <Link
        href="/"
        className="shrink-0 text-base font-bold tracking-wide text-vn-gold transition-transform duration-300 ease-out hover:[transform:rotateX(-12deg)_translateZ(8px)] motion-reduce:transition-none md:text-lg"
      >
        MỘT VÒNG SÀI GÒN
      </Link>
      <nav
        ref={navRef}
        aria-label="Điều hướng chính"
        className="order-last -mx-4 flex w-[calc(100%+2rem)] snap-x gap-1 overflow-x-auto overscroll-x-contain whitespace-nowrap px-4 text-sm font-medium [scrollbar-width:none] [&::-webkit-scrollbar]:hidden max-lg:[mask-image:linear-gradient(to_right,transparent,#000_16px,#000_calc(100%-28px),transparent)] md:order-none md:mx-0 md:w-auto md:min-w-0 md:flex-1 md:px-1 lg:flex-none lg:gap-5 lg:px-0"
      >
        {links.map((l) => {
          const active = pathname.startsWith(l.href);
          return (
            <Link
              key={l.href}
              href={l.href}
              aria-current={active ? "page" : undefined}
              className={`relative snap-center px-2 py-2 transition-[transform,color] duration-300 ease-out active:scale-95 lg:px-0 lg:py-1 hover:text-vn-gold hover:[transform:translateY(-2px)_rotateX(-14deg)] motion-reduce:transition-none ${
                active ? "text-vn-gold" : ""
              } after:absolute after:inset-x-2 after:bottom-0 lg:after:inset-x-0 lg:after:-bottom-0.5 after:h-0.5 after:origin-left after:rounded after:bg-vn-gold after:transition-transform after:duration-300 ${
                active ? "after:scale-x-100" : "after:scale-x-0 hover:after:scale-x-100"
              }`}
            >
              {l.label}
            </Link>
          );
        })}
      </nav>
      <div className="shrink-0">
        <AudioToggle />
      </div>
    </header>
  );
}
