import HeroCanvas from "@/components/3d/scenes/HeroCanvas";

export const metadata = { title: "TP. Hồ Chí Minh trên bản đồ" };

export default function Page() {
  return (
    <main className="relative h-dvh w-full overflow-hidden">
      <div className="absolute inset-0">
        <HeroCanvas interactive />
      </div>
    </main>
  );
}
