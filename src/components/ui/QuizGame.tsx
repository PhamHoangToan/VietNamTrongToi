"use client";

import { useState } from "react";
import { quizQuestions } from "@/lib/quiz";

export default function QuizGame() {
  const [i, setI] = useState(0);
  const [picked, setPicked] = useState<number | null>(null);
  const [score, setScore] = useState(0);
  const total = quizQuestions.length;
  const done = i >= total;

  function pick(n: number) {
    if (picked !== null) return;
    setPicked(n);
    if (n === quizQuestions[i].correctIndex) setScore((s) => s + 1);
  }
  function next() {
    setPicked(null);
    setI((v) => v + 1);
  }
  function restart() {
    setI(0);
    setPicked(null);
    setScore(0);
  }

  if (total === 0) return <p className="mt-4 text-sm">Chưa có câu hỏi được kiểm chứng.</p>;

  if (done) {
    return (
      <div className="mt-4 rounded bg-vn-deep/70 p-4">
        <p className="text-lg font-bold">
          Bạn trả lời đúng {score}/{total} câu.
        </p>
        <button onClick={restart} className="mt-3 rounded bg-vn-red px-4 py-2 font-bold hover:brightness-110">
          Làm lại
        </button>
      </div>
    );
  }

  const q = quizQuestions[i];
  return (
    <div className="mt-4 rounded bg-vn-deep/70 p-4">
      <p className="text-xs text-vn-cream/60">
        Câu {i + 1}/{total} · Đúng: {score}
      </p>
      <h3 className="mt-1 text-lg font-bold">{q.question}</h3>
      <ul className="mt-3 space-y-2">
        {q.options.map((o, n) => {
          const state =
            picked === null
              ? "border-vn-cream/30 hover:border-vn-gold"
              : n === q.correctIndex
                ? "border-vn-green bg-vn-green/40"
                : n === picked
                  ? "border-vn-red bg-vn-red/30"
                  : "border-vn-cream/20 opacity-60";
          return (
            <li key={o}>
              <button
                onClick={() => pick(n)}
                disabled={picked !== null}
                className={`w-full rounded border px-3 py-2 text-left ${state}`}
              >
                {o}
              </button>
            </li>
          );
        })}
      </ul>
      {picked !== null && (
        <div className="mt-3 text-sm" role="status">
          <p className="font-bold">{picked === q.correctIndex ? "Chính xác." : "Chưa đúng."}</p>
          <p className="text-vn-cream/90">{q.explanation}</p>
          <ul className="mt-1 list-disc pl-5 text-xs">
            {q.sources.map((s) => (
              <li key={s.url}>
                <a href={s.url} target="_blank" rel="noopener noreferrer" className="underline hover:text-vn-gold">
                  {s.name}
                </a>
              </li>
            ))}
          </ul>
          <button onClick={next} className="mt-3 rounded bg-vn-red px-4 py-2 font-bold hover:brightness-110">
            {i + 1 === total ? "Xem kết quả" : "Câu tiếp theo"}
          </button>
        </div>
      )}
    </div>
  );
}
