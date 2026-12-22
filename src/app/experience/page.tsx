import { quizQuestions } from "@/lib/quiz";
import QuizGame from "@/components/ui/QuizGame";
import MessageWall from "@/components/ui/MessageWall";

export const metadata = { title: "Trải nghiệm tương tác" };

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-3xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Trải nghiệm tương tác</h1>
      <section aria-labelledby="quiz-title" className="mt-6">
        <h2 id="quiz-title" className="text-2xl font-bold text-vn-gold">
          Đố vui {quizQuestions.length} câu
        </h2>
        <p className="mt-1 text-sm text-vn-cream/70">
          Mọi câu hỏi lấy từ nội dung đã có nguồn trong trang Không gian, Lịch sử, Văn hóa và Tương lai về TP. Hồ Chí Minh.
        </p>
        <QuizGame />
      </section>
      <MessageWall />
    </main>
  );
}
