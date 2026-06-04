import type { Metadata } from "next";
import Link from "next/link";

import "./globals.css";

export const metadata: Metadata = {
  title: "Nextgen Blog",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>
        <div className="position-absolute top-0 start-50 w-75 translate-middle-x">
          <header className="mt-4">
            <div className="d-flex justify-content-between mb-4">
              <div>
                <Link className="link-secondary me-2 link-offset-2" href="/">Home</Link>
              </div>
              <div>
                <Link className="link-secondary me-2 link-offset-2 link-underline-opacity-25 link-underline-opacity-100-hover" href="/admin">Admin</Link>
              </div>
            </div>
          </header>
          <main className="mt-5 mx-md-5">
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
