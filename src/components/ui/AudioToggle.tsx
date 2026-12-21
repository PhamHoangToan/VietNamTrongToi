// Chưa có file âm thanh nào (xem registry/assets.json: audio = MISSING).
// Không giả lập phát nhạc: nút bị vô hiệu và nói rõ lý do.
export default function AudioToggle() {
  return (
    <button
      type="button"
      disabled
      title="Chưa có tài nguyên âm thanh"
      className="rounded border border-vn-cream/40 px-3 py-1 text-xs text-vn-cream/60"
    >
      Âm thanh: chưa có
    </button>
  );
}
