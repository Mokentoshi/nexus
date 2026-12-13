import "./styles.css";
import "@xyflow/react/dist/style.css";
import { GeistSans } from "geist/font/sans";
export const metadata = { title: "NEXUS — Agent OS" };
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={GeistSans.className}>{children}</body>
    </html>
  );
}
