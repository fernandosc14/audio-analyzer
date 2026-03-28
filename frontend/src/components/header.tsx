import React from "react";

const Header = ({ children }: { children?: React.ReactNode }) => {
  return (
    <header className="w-full flex items-center justify-between px-6 py-4 bg-background border-b">
      <div className="title-highlight tracking-wide">Audio Mix Analyzer</div>
      <div>{children}</div>
    </header>
  );
};

export default Header;
