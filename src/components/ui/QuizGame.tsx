"use client";

import { useState } from "react";
import { quizQuestions } from "@/lib/quiz";
import type { QuizQuestion } from "@/types/data";

interface Round {
  q: QuizQuestion;
  opts: { text: string; correct: boolean }[];
  picked: number | null;
}

function shuffle<T>(a: T[]): T[] {
  const r = [...a];
  for (let i = r.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [r[i], r[j]] = [r[j], r[i]];
  }
  return r;
}

const COUNTS = [5, 10];

export default function QuizGame() {
  const total = quizQuestions.length;
  const [rounds, setRounds] = useState<Round[] | null>(null);
  const [i, setI] = useState(0);

  function start(n: number) {
    // Xáo ở sự kiện bấm (không phải lúc render) để HTML tĩnh và trình duyệt không lệch nhau.
    setRounds(
      shuffle(quizQuestions)
        .slice(0, n)
        .map((q) => ({ q, opts: shuffle(q.options.map((text, k) => ({ text, correct: k === q.correctIndex }))), picked: null })),
    );
    setI(0);
  }

  if (total === 0) return <p className="mt-4 text-base">Chưa có câu hỏi được kiểm chứng.</p>;

  if (!rounds) {
    return (
      <div className="mt-4 rounded bg-vn-deep/70 p-4">
        <p className="font-bold">Chọn số câu cho lượt chơi (câu hỏi và đáp án được xáo ngẫu nhiên):</p>
        <div className="mt-3 flex flex-wrap gap-2">
          {[...COUNTS.filter((n) => n < total), total].map((n) => (
            <button key={n} onClick={() => start(n)} className="rounded bg-vn-red px-4 py-2 font-bold hover:brightness-110">
              {n === total ? `Tất cả ${n} câu` : `${n} câu`}
            </button>
          ))}
        </div>
      </div>
    );
  }

  const score = rounds.filter((r) => r.picked !== null && r.opts[r.picked].correct).length;

  if (i >= rounds.length) {
    const wrong = rounds.filter((r) => r.picked === null || !r.opts[r.picked].correct);
    return (
      <div className="mt-4 rounded bg-vn-deep/70 p-4">
        <p className="text-lg font-bold">
          Bạn trả lời đúng {score}/{rounds.length} câu.
        </p>
        {wrong.length > 0 && (
          <section className="mt-3" aria-label="Các câu cần xem lại">
            <h3 className="font-bold">Câu cần xem lại</h3>
            <ul className="mt-2 space-y-3 text-base">
              {wrong.map((r) => (
                <li key={r.q.id} className="rounded bg-vn-cream/10 p-2">
                  <p className="font-bold">{r.q.question}</p>
                  <p>
                    Đáp án đúng: <strong>{r.q.options[r.q.correctIndex]}</strong>
                  </p>
                  <p className="text-vn-cream/90">{r.q.explanation}</p>
                  <ul className="mt-1 list-disc pl-5 text-sm">
                    {r.q.sources.map((s) => (
                      <li key={s.url}>
                        <a href={s.url} target="_blank" rel="noopener noreferrer" className="underline hover:text-vn-gold">
                          {s.name}
                        </a>
                      </li>
                    ))}
                  </ul>
                </li>
              ))}
            </ul>
          </section>
        )}
        <button onClick={() => setRounds(null)} className="mt-3 rounded bg-vn-red px-4 py-2 font-bold hover:brightness-110">
          Chơi lượt mới
        </button>
      </div>
    );
  }

  const r = rounds[i];
  function pick(n: number) {
    if (r.picked !== null) return;
    setRounds(rounds!.map((x, k) => (k === i ? { ...x, picked: n } : x)));
  }
  return (
    <div className="mt-4 rounded bg-vn-deep/70 p-4">
      <p className="text-sm text-vn-cream/90">
        Câu {i + 1}/{rounds.length} · Đúng: {score}
      </p>
      <h3 className="mt-1 text-lg font-bold">{r.q.question}</h3>
      <ul className="mt-3 space-y-2">
        {r.opts.map((o, n) => {
          const state =
            r.picked === null
              ? "border-vn-cream/30 hover:border-vn-gold"
              : o.correct
                ? "border-vn-green bg-vn-green/40"
                : n === r.picked
                  ? "border-vn-red bg-vn-red/30"
                  : "border-vn-cream/20 opacity-60";
          return (
            <li key={o.text}>
              <button onClick={() => pick(n)} disabled={r.picked !== null} className={`w-full rounded border px-3 py-2 text-left ${state}`}>
                {o.text}
              </button>
            </li>
          );
        })}
      </ul>
      {r.picked !== null && (
        <div className="mt-3 text-base" role="status">
          <p className="font-bold">{r.opts[r.picked].correct ? "Chính xác." : "Chưa đúng."}</p>
          <p className="text-vn-cream/90">{r.q.explanation}</p>
          <ul className="mt-1 list-disc pl-5 text-sm">
            {r.q.sources.map((s) => (
              <li key={s.url}>
                <a href={s.url} target="_blank" rel="noopener noreferrer" className="underline hover:text-vn-gold">
                  {s.name}
                </a>
              </li>
            ))}
          </ul>
          <button onClick={() => setI(i + 1)} className="mt-3 rounded bg-vn-red px-4 py-2 font-bold hover:brightness-110">
            {i + 1 === rounds.length ? "Xem kết quả" : "Câu tiếp theo"}
          </button>
        </div>
      )}
    </div>
  );
}
