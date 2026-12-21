// Tường lời nhắn MVP: chỉ lưu trong LocalStorage của trình duyệt này, không có máy chủ.
// Muốn chuyển sang Supabase sau này chỉ cần thay 3 hàm load/add/remove.
export type WallMessage = { id: string; author: string; text: string; createdAt: string };

const KEY = "vntt.messages.v1";
export const MAX_TEXT = 200;
export const MAX_AUTHOR = 40;

// shortcut: danh sách từ thô tục tiếng Việt rất ngắn, khớp nguyên từ có dấu; mở rộng khi có danh sách được duyệt.
const BAD = ["lồn", "cặc", "địt", "đụ", "đm", "đmm", "vcl", "vl", "cc", "buồi", "đéo", "cứt"];

export function sanitize(s: string): string {
  return s.replace(/[\u0000-\u001f\u007f<>]/g, " ").replace(/\s+/g, " ").trim();
}

export function hasProfanity(s: string): boolean {
  return s.toLowerCase().split(/[^\p{L}\p{N}]+/u).some((w) => BAD.includes(w));
}

export function validate(author: string, text: string): string | null {
  if (!text) return "Hãy nhập lời nhắn.";
  if (text.length > MAX_TEXT) return `Lời nhắn tối đa ${MAX_TEXT} ký tự.`;
  if (author.length > MAX_AUTHOR) return `Tên tối đa ${MAX_AUTHOR} ký tự.`;
  if (hasProfanity(text) || hasProfanity(author)) return "Nội dung chứa từ ngữ không phù hợp.";
  return null;
}

export function loadMessages(): WallMessage[] {
  try {
    const v = JSON.parse(localStorage.getItem(KEY) ?? "[]");
    return Array.isArray(v) ? v.filter((m) => m && typeof m.id === "string" && typeof m.text === "string") : [];
  } catch {
    return [];
  }
}

function save(list: WallMessage[]) {
  localStorage.setItem(KEY, JSON.stringify(list));
}

export function addMessage(author: string, text: string): WallMessage[] {
  const m: WallMessage = {
    id: crypto.randomUUID(),
    author: author || "Ẩn danh",
    text,
    createdAt: new Date().toISOString(),
  };
  const list = [m, ...loadMessages()];
  save(list);
  return list;
}

export function removeMessage(id: string): WallMessage[] {
  const list = loadMessages().filter((m) => m.id !== id);
  save(list);
  return list;
}
