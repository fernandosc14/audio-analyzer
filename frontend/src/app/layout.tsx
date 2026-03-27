"use client";

import "./globals.css";

interface LayoutProps {
  children: React.ReactNode;
}

const Layout = ({ children }: LayoutProps) => {
  return (
    <html>
      <body>
        <div className="h-full">
          {children}
        </div>
      </body>
    </html>
  );
};

export default Layout;
