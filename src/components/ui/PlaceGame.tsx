"use client";

import { useState } from "react";
import Link from "next/link";
import { allLocations, hasPin } from "@/lib/locations";
import { isConfirmed } from "@/lib/verification";
import { useMapStore } from "@/store/useMapStore";

const places = allLocations.filter((l) => l.clue && isConfirmed(l.status));

function shuffle<T>(a: T[]): T[] {
  const r = [...a];
  for (let i = r.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [r[i], r[j]] = [r[j], r[i]];
  }
  return r;
}

interface Round {
  id: string;
  options: string[]; // id các địa danh
  picked: string | null;
}

// Đoán địa danh từ gợi ý (không nêu tên); mỗi gợi ý rút từ mô tả đã có nguồn của địa danh.
export default function PlaceGame() {
  const [rounds, setRounds] = useState<Round[] | null>(null);
  const [i, setI] = useState(0);
  const setSelected = useMapStore((s) => s.setSelected);

  if (places.length < 4) return null;

  function start() {
    setRounds(
      shuffle(places).map((p) => ({
        id: p.id,
        options: shuffle([p.id, ...shuffle(places.filter((o) => o.id !== p.id)).slice(0, 3).map((o) => o.id)]),
        picked: null,
      })),
    );
    setI(0);
  }

  const title = (id: string) => places.find((p) => p.id === id)!.titleVi;

  if (!rounds) {
    return (
      <button onClick={start} className="mt-4 rounded bg-vn-red px-4 py-2 font-bold hover:brightness-110">
        Bắt đầu ({places.length} địa danh)
      </button>
    );
  }

  const score = rounds.filter((r) => r.picked === r.id).length;
  if (i >= rounds.length) {
    return (
      <div className="mt-4 rounded bg-vn-deep/70 p-4">
        <p className="text-lg font-bold">
          Bạn đoán đúng {score}/{rounds.length} địa danh.
        </p>
        <button onClick={() => setRounds(null)} className="mt-3 rounded bg-vn-red px-4 py-2 font-bold hover:brightness-110">
          Chơi lại
        </button>
      </div>
    );
  }

  const r = rounds[i];
  const place = places.find((p) => p.id === r.id)!;
  return (
    <div className="mt-4 rounded bg-vn-deep/70 p-4">
      <p className="text-sm text-vn-cream/90">
        Địa danh {i + 1}/{rounds.length} · Đúng: {score}
      </p>
      <p className="mt-1 text-base leading-relaxed">{place.clue}</p>
      <ul className="mt-3 space-y-2">
        {r.options.map((id) => {
          const state =
            r.picked === null
              ? "border-vn-cream/30 hover:border-vn-gold"
              : id === r.id
                ? "border-vn-green bg-vn-green/40"
                : id === r.picked
                  ? "border-vn-red bg-vn-red/30"
                  : "border-vn-cream/20 opacity-60";
          return (
            <li key={id}>
              <button
                onClick={() => r.picked === null && setRounds(rounds.map((x, k) => (k === i ? { ...x, picked: id } : x)))}
                disabled={r.picked !== null}
                className={`w-full rounded border px-3 py-2 text-left ${state}`}
              >
                {title(id)}
              </button>
            </li>
          );
        })}
      </ul>
      {r.picked !== null && (
        <div className="mt-3 text-base" role="status">
          <p className="font-bold">{r.picked === r.id ? "Chính xác." : `Chưa đúng. Đáp án là ${place.titleVi}.`}</p>
          <ul className="mt-1 list-disc pl-5 text-sm">
            {place.sources.map((s) => (
              <li key={s.url}>
                <a href={s.url} target="_blank" rel="noopener noreferrer" className="underline hover:text-vn-gold">
                  {s.name}
                </a>
              </li>
            ))}
          </ul>
          {hasPin(place) && (
            <Link href="/space" onClick={() => setSelected(place.id)} className="mt-2 inline-block underline hover:text-vn-gold">
              Xem trên bản đồ
            </Link>
          )}
          <div>
            <button onClick={() => setI(i + 1)} className="mt-3 rounded bg-vn-red px-4 py-2 font-bold hover:brightness-110">
              {i + 1 === rounds.length ? "Xem kết quả" : "Địa danh tiếp theo"}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
