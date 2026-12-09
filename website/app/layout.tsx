import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Životný cyklus automatizovaných účtov na sociálnych sieťach",
  description:
    "Projekt diplomovej práce: zľudšťovanie automatizovaného ovládania prehliadača a jeho meranie proti ľudským dátam a detektorom botov.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="sk">
      <body>{children}</body>
    </html>
  );
}
