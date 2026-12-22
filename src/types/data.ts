// Quy tắc toàn vẹn dữ liệu: không bịa; mọi bản ghi phải có trạng thái xác minh.
export type VerificationStatus =
  | "VERIFIED" // có nguồn chính thống xác nhận
  | "CROSS_CHECKED" // đối chiếu nhiều nguồn
  | "UNVERIFIED" // chưa xác nhận nguồn hoặc độ chính xác
  | "PLACEHOLDER" // tài nguyên hình ảnh tạm
  | "MISSING"; // dữ liệu bắt buộc chưa có

export type Region = "bac" | "trung" | "nam";

export type LocationCategory = "heritage-site" | "natural-heritage" | "landmark";

export interface SourceRef {
  name: string;
  url: string;
}

/** Bản ghi nguồn dữ liệu / tài nguyên (docs: mục 10 của yêu cầu). */
export interface RegistryRecord {
  id: string;
  dataType: string;
  sourceName: string;
  sourceUrl: string | null;
  license: string | null;
  status: VerificationStatus;
  lastChecked: string | null; // ISO date; null = chưa kiểm tra
  usageNotes: string;
}

export interface ContentBase {
  id: string;
  titleVi: string;
  description: string | null;
  sources: SourceRef[];
  status: VerificationStatus;
}

export interface LocationItem extends ContentBase {
  /** Gợi ý không nêu tên, rút từ chính phần mô tả đã có nguồn; dùng cho trò đoán địa danh. */
  clue?: string;
  category: LocationCategory;
  region: Region;
  /** null cho tới khi tọa độ được xác minh; không hiển thị marker khi null. */
  coordinates: { lat: number; lng: number } | null;
  /** Trạng thái xác minh của riêng tọa độ (status là của phần nội dung mô tả). */
  coordinatesStatus: VerificationStatus;
  /** Nguồn của tọa độ (khác với `sources` là nguồn của nội dung mô tả). */
  coordinateSources: SourceRef[];
  contentNotes?: string[];
  coordinateCheck?: { maxDistanceKm: number; note: string; officialSourceRead: boolean };
  significance: string | null;
  imagePath: string | null;
  modelPath: string | null;
}

export interface ArtifactItem extends ContentBase {
  origin: string | null;
  significance: string | null;
  contentNotes: string[];
  imagePath: string | null;
  modelPath: string | null;
}

export interface HistoryPeriod extends ContentBase {
  period: string;
  contentNotes: string[];
  relatedLocationId: string | null;
}

export interface HistoryFigure extends ContentBase {
  role: string;
  contentNotes: string[];
}

export interface CultureTopic extends ContentBase {
  tag: string;
  contentNotes: string[];
}

export interface QuizQuestion {
  id: string;
  question: string;
  options: string[];
  correctIndex: number;
  explanation: string;
  sources: SourceRef[];
  /** id các mục nội dung đã xác minh mà câu hỏi dựa vào. */
  basedOn: string[];
  status: VerificationStatus;
}

export interface FutureMilestone {
  year: number;
  when: string;
  text: string;
}

export interface FutureTopic extends ContentBase {
  milestones?: FutureMilestone[];
  docType: string;
  /** Chỉ là mục tiêu, cam kết, kế hoạch chính thức; không phải kết quả đã đạt. */
  officialTargets: string[];
  contentNotes: string[];
}
