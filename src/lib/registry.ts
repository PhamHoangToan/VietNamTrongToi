import sources from "@/data/registry/data-sources.json";
import assets from "@/data/registry/assets.json";
import type { RegistryRecord } from "@/types/data";

export const dataSources = sources as RegistryRecord[];
export const assetRecords = assets as (RegistryRecord & { format?: string })[];
