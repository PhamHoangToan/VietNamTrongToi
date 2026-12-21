import artifacts from "@/data/artifacts.json";
import topics from "@/data/culture.json";
import { isConfirmed } from "@/lib/verification";
import type { ArtifactItem, CultureTopic } from "@/types/data";

export const allArtifacts = artifacts as ArtifactItem[];
export const cultureTopics = (topics as CultureTopic[]).filter((t) => isConfirmed(t.status));
