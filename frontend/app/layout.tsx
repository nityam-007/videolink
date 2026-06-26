import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import "./globals.css";
import { Toaster } from "@/components/ui/toaster";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const mono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: "VideoLink — Extract Videos from Any Webpage",
  description:
    "Instantly extract and download videos from any webpage. Supports MP4, WebM, HLS streams, and more.",
  keywords: ["video extractor", "download video", "video link", "mp4 downloader"],
  openGraph: {
    title: "VideoLink",
    description: "Extract videos from any webpage instantly",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`${inter.variable} ${mono.variable} dark`}>
      <body className="font-sans">
        {children}
        <Toaster />
      </body>
    </html>
  );
}
