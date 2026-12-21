import locations from "@/data/locations.json";
import type { LocationItem, Region, LocationCategory } from "@/types/data";
import { isConfirmed } from "@/lib/verification";

export const allLocations = locations as unknown as LocationItem[];
/** Chỉ địa danh có tọa độ đã xác nhận mới được đặt pin trên bản đồ. */
export const hasPin = (l: LocationItem) => !!l.coordinates && isConfirmed(l.coordinatesStatus);
export const getLocation = (id: string | null) => allLocations.find((l) => l.id === id) ?? null;

export const regionLabel: Record<Region, string> = { bac: "Miền Bắc", trung: "Miền Trung", nam: "Miền Nam" };
export const categoryLabel: Record<LocationCategory, string> = {
  "heritage-site": "Di tích, di sản văn hóa",
  "natural-heritage": "Di sản thiên nhiên",
  landmark: "Địa danh, biểu tượng",
};
