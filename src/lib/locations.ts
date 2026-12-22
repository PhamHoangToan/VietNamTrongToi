import locations from "@/data/locations.json";
import type { LocationItem, Region, LocationCategory } from "@/types/data";
import { isConfirmed } from "@/lib/verification";

export const allLocations = locations as unknown as LocationItem[];
/** Chỉ địa danh có tọa độ đã xác nhận mới được đặt pin trên bản đồ. */
// Bản đồ chỉ gồm TP. Hồ Chí Minh sau sáp nhập: chỉ giữ địa danh có tọa độ nằm trong khung bao của thành phố.
// shortcut: khung bao (không phải đa giác), đủ để loại địa danh ở xa; đổi sang kiểm tra đa giác nếu thêm địa danh sát ranh giới.
const HCM_BBOX = { west: 106.32, south: 8.62, east: 107.58, north: 11.51 };
export const mapLocations = allLocations.filter((l) => l.coordinates && l.coordinates.lng >= HCM_BBOX.west && l.coordinates.lng <= HCM_BBOX.east && l.coordinates.lat >= HCM_BBOX.south && l.coordinates.lat <= HCM_BBOX.north);
export const hasPin = (l: LocationItem) => !!l.coordinates && isConfirmed(l.coordinatesStatus);
export const getLocation = (id: string | null) => allLocations.find((l) => l.id === id) ?? null;

export const regionLabel: Record<Region, string> = { bac: "Miền Bắc", trung: "Miền Trung", nam: "Miền Nam" };
export const categoryLabel: Record<LocationCategory, string> = {
  "heritage-site": "Di tích, di sản văn hóa",
  "natural-heritage": "Di sản thiên nhiên",
  landmark: "Địa danh, biểu tượng",
};
