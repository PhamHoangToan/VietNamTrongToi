export default function ContentNotes({ notes }: { notes: string[] }) {
  if (notes.length === 0) return null;
  return (
    <div className="mt-3 rounded bg-vn-cream/10 p-2 text-xs text-vn-cream/80">
      <strong>Lưu ý về dữ liệu</strong>
      <ul className="list-disc pl-4">
        {notes.map((n) => (
          <li key={n}>{n}</li>
        ))}
      </ul>
    </div>
  );
}
