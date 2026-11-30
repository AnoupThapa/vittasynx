import "./globals.css";
import type { ReactNode } from "react";

export const metadata = {
  title: "Vittasynx — Receivables intelligence",
  description: "Know what you are owed, how late customers pay and what needs attention.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        {process.env.NEXT_PUBLIC_VX_ENV_BANNER && (
          <div role="status" style={{ background: "#7a2e0e", color: "#fff", textAlign: "center", padding: "6px 12px", fontSize: 13, fontWeight: 600 }}>
            {process.env.NEXT_PUBLIC_VX_ENV_BANNER}
          </div>
        )}
        {children}
      </body>
    </html>
  );
}
