export default function PagePlaceholder({ title, note }: { title: string; note: string }) {
  return (
    <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col justify-center px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">{title}</h1>
      <p className="mt-4 text-vn-cream/80">{note}</p>
      <p className="mt-2 text-sm text-vn-cream/60">Trang này chưa được xây dựng.</p>
    </main>
  );
}
