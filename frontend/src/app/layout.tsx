"use client";

import "./globals.css";
import { Toaster } from "sonner";

interface LayoutProps {
  children: React.ReactNode;
}

const Layout = ({ children }: LayoutProps) => {
  return (
    <html>
      <body>
        <div className="h-full">
          {children}
          <Toaster />
        </div>
      </body>
    </html>
  );
};

export default Layout;
