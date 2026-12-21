import data from "@/data/quiz.json";
import { isConfirmed } from "@/lib/verification";
import type { QuizQuestion } from "@/types/data";

// Chỉ dùng câu hỏi đã xác minh.
export const quizQuestions = (data as QuizQuestion[]).filter((q) => isConfirmed(q.status));
