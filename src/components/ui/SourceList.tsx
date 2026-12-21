import type { SourceRef } from "@/types/data";

export default function SourceList({ sources }: { sources: SourceRef[] }) {
  return (
    <ul className="list-disc pl-5 text-xs">
      {sources.map((s) => (
        <li key={s.url}>
          <a href={s.url} target="_blank" rel="noopener noreferrer" className="underline hover:text-vn-gold">
            {s.name}
          </a>
        </li>
      ))}
    </ul>
  );
}
