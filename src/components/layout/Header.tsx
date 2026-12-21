import Link from "next/link";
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
  return (
    <header className="fixed inset-x-0 top-0 z-20 flex flex-wrap items-center justify-between gap-x-4 gap-y-1 bg-vn-deep/70 px-4 py-3 backdrop-blur md:px-8">
      <Link href="/" className="text-base font-bold tracking-wide text-vn-gold md:text-lg">
        VIỆT NAM TRONG TÔI
      </Link>
      <nav aria-label="Điều hướng chính" className="order-last flex w-full gap-4 overflow-x-auto whitespace-nowrap text-sm font-medium md:order-none md:w-auto md:gap-5">
        {links.map((l) => (
          <Link key={l.href} href={l.href} className="hover:text-vn-gold">
            {l.label}
          </Link>
        ))}
      </nav>
      <AudioToggle />
    </header>
  );
}
