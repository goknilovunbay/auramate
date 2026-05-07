import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { Navbar } from "@/components/Navbar";
import { Chatbot } from "@/components/Chatbot";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "AuraMate Dashboard",
  description: "KKi̇şi̇sel Kozmetik Asistanınız",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="tr">
      <body className={`${geistSans.variable} ${geistMono.variable} antialiased bg-background text-foreground flex flex-col h-screen overflow-hidden`}>
        {/* Üst Menü (Navbar) */}
        <Navbar />

        {/* Sağ İçerik Alanı */}
        <main className="flex-1 flex overflow-hidden relative">
          <div className="w-full max-w-full h-full">
            {children}
          </div>
        </main>
        
        {/* Yüzen Chatbot */}
        <Chatbot />
      </body>
    </html>
  );
}
