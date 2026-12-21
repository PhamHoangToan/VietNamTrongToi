import periods from "@/data/historical-timeline.json";
import figures from "@/data/historical-figures.json";
import { isConfirmed } from "@/lib/verification";
import type { HistoryFigure, HistoryPeriod } from "@/types/data";

// Chỉ trả nội dung đã xác minh; mục chưa xác minh không hiển thị như sự thật.
export const historyPeriods = (periods as HistoryPeriod[]).filter((p) => isConfirmed(p.status));
export const historyFigures = (figures as HistoryFigure[]).filter((f) => isConfirmed(f.status));
