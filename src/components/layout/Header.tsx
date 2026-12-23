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
      className={`fixed inset-x-0 top-0 z-20 flex flex-wrap items-center justify-between gap-x-4 gap-y-1 px-4 backdrop-blur-md transition-[transform,padding,background-color,box-shadow] duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] motion-reduce:transition-none md:px-8 ${
        scrolled ? "bg-vn-deep/85 py-2 shadow-lg shadow-black/30" : "bg-vn-deep/60 py-3"
      } ${hidden ? "-translate-y-full" : "translate-y-0"}`}
    >
      <Link
        href="/"
        className="text-base font-bold tracking-wide text-vn-gold transition-transform duration-300 ease-out hover:[transform:rotateX(-12deg)_translateZ(8px)] motion-reduce:transition-none md:text-lg"
      >
        MỘT VÒNG SÀI GÒN
      </Link>
      <nav aria-label="Điều hướng chính" className="order-last flex w-full gap-4 overflow-x-auto whitespace-nowrap text-sm font-medium md:order-none md:w-auto md:gap-5">
        {links.map((l) => {
          const active = pathname.startsWith(l.href);
          return (
            <Link
              key={l.href}
              href={l.href}
              aria-current={active ? "page" : undefined}
              className={`relative py-1 transition-[transform,color] duration-300 ease-out hover:-translate-y-0.5 hover:text-vn-gold hover:[transform:translateY(-2px)_rotateX(-14deg)] motion-reduce:transition-none ${
                active ? "text-vn-gold" : ""
              } after:absolute after:inset-x-0 after:-bottom-0.5 after:h-0.5 after:origin-left after:rounded after:bg-vn-gold after:transition-transform after:duration-300 ${
                active ? "after:scale-x-100" : "after:scale-x-0 hover:after:scale-x-100"
              }`}
            >
              {l.label}
            </Link>
          );
        })}
      </nav>
      <AudioToggle />
    </header>
  );
}
