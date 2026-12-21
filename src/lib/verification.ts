import type { VerificationStatus } from "@/types/data";

/** Chỉ VERIFIED và CROSS_CHECKED được hiển thị như sự thật; còn lại phải gắn nhãn. */
export const isConfirmed = (s: VerificationStatus) => s === "VERIFIED" || s === "CROSS_CHECKED";

export const statusLabelVi: Record<VerificationStatus, string> = {
  VERIFIED: "Đã xác minh",
  CROSS_CHECKED: "Đã đối chiếu nhiều nguồn",
  UNVERIFIED: "Chưa xác minh",
  PLACEHOLDER: "Hình ảnh tạm",
  MISSING: "Chưa có dữ liệu",
};
