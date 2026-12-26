import type { Metadata } from "next";
import { Dancing_Script } from "next/font/google";
import "./globals.css";
import Header from "@/components/layout/Header";

// Font viết tay cho toàn site (Dancing Script, giấy phép OFL, có tiếng Việt). Muốn quay lại font cũ: dùng Be_Vietnam_Pro ở đây và ở globals.css.
const siteFont = Dancing_Script({
  variable: "--font-site",
  subsets: ["vietnamese", "latin"],
  weight: ["400", "500", "600", "700"],
});

export const metadata: Metadata = {
  title: "Một Vòng Sài Gòn – TP. Hồ Chí Minh",
  description: "Một hành trình – Ngàn sắc màu – Vạn niềm tự hào",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="vi" className={`${siteFont.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col">
        <Header />
        {children}
      </body>
    </html>
  );
}
