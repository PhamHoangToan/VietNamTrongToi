"use client";

import { useEffect, useState, type FormEvent } from "react";
import samples from "@/data/sample-messages.json";
import {
  MAX_AUTHOR,
  MAX_TEXT,
  addMessage,
  loadMessages,
  removeMessage,
  sanitize,
  validate,
  type WallMessage,
} from "@/lib/messages";

export default function MessageWall() {
  const [list, setList] = useState<WallMessage[]>([]);
  const [author, setAuthor] = useState("");
  const [text, setText] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Đọc LocalStorage chỉ có ở trình duyệt, nên phải nạp sau khi mount.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setList(loadMessages());
  }, []);

  function submit(e: FormEvent) {
    e.preventDefault();
    const a = sanitize(author);
    const t = sanitize(text);
    const err = validate(a, t);
    setError(err);
    if (err) return;
    try {
      setList(addMessage(a, t));
      setText("");
    } catch {
      setError("Không lưu được vào trình duyệt (bộ nhớ đầy hoặc bị chặn).");
    }
  }

  return (
    <section aria-labelledby="wall-title" className="mt-8">
      <h2 id="wall-title" className="text-2xl font-bold text-vn-gold">
        Tường lời nhắn
      </h2>
      <p className="mt-2 rounded bg-vn-cream/10 p-3 text-base text-vn-cream/95">
        Lời nhắn chỉ được lưu trong trình duyệt của bạn trên thiết bị này. Không có máy chủ, không đồng bộ, và người
        khác không thấy được. Xóa dữ liệu trình duyệt sẽ làm mất lời nhắn.
      </p>
      <form onSubmit={submit} className="mt-4 space-y-3">
        <label className="block text-base">
          Tên (không bắt buộc)
          <input
            value={author}
            maxLength={MAX_AUTHOR}
            onChange={(e) => setAuthor(e.target.value)}
            className="mt-1 w-full rounded border border-vn-cream/30 bg-vn-deep/60 px-3 py-2 text-vn-cream"
          />
        </label>
        <label className="block text-base">
          Lời nhắn gửi TP. Hồ Chí Minh
          <textarea
            value={text}
            maxLength={MAX_TEXT}
            rows={3}
            onChange={(e) => setText(e.target.value)}
            className="mt-1 w-full rounded border border-vn-cream/30 bg-vn-deep/60 px-3 py-2 text-vn-cream"
          />
          <span className="text-sm text-vn-cream/90">
            {text.length}/{MAX_TEXT}
          </span>
        </label>
        {error && (
          <p role="alert" className="text-base text-vn-gold">
            {error}
          </p>
        )}
        <button type="submit" className="rounded bg-vn-red px-4 py-2 font-bold text-vn-cream hover:brightness-110">
          Gửi lời nhắn
        </button>
      </form>
      <h3 className="mt-6 text-base font-bold">Lời nhắn của bạn</h3>
      <ul className="mt-2 space-y-3">
        {list.length === 0 && <li className="text-base text-vn-cream/90">Chưa có lời nhắn nào.</li>}
        {list.map((m) => (
          <li key={m.id} className="rounded bg-vn-deep/70 p-3">
            <p className="whitespace-pre-wrap break-words">{m.text}</p>
            <div className="mt-2 flex items-center justify-between text-sm text-vn-cream/90">
              <span>
                {m.author} · {new Date(m.createdAt).toLocaleString("vi-VN")}
              </span>
              <button
                type="button"
                onClick={() => setList(removeMessage(m.id))}
                className="underline hover:text-vn-gold"
                aria-label={`Xóa lời nhắn của ${m.author}`}
              >
                Xóa
              </button>
            </div>
          </li>
        ))}
      </ul>
      <h3 className="mt-8 text-base font-bold">Lời nhắn mẫu</h3>
      <p className="mt-1 text-sm text-vn-cream/90">
        Do dự án soạn để minh họa, không phải lời nhắn của người dùng thật; không lưu và không xóa được.
      </p>
      <ul className="mt-2 space-y-2">
        {samples.map((m) => (
          <li key={m.id} className="rounded border border-dashed border-vn-cream/30 p-3 text-base text-vn-cream/95">
            <p>{m.text}</p>
            <p className="mt-1 text-sm text-vn-cream/90">{m.author}</p>
          </li>
        ))}
      </ul>
    </section>
  );
}
