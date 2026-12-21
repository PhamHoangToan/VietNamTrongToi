import data from "@/data/future-vietnam.json";
import { isConfirmed } from "@/lib/verification";
import type { FutureTopic } from "@/types/data";

export const futureTopics = (data as FutureTopic[]).filter((t) => isConfirmed(t.status));
