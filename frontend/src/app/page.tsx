"use client";

import * as React from "react";

import Navbar from "@/components/navbar";
import HeroSection from "@/components/hero-section";

import { navigationData } from "@/navigationData";

export default function Home() {
  const [loading, setLoading] = React.useState(false);

  return (
    <div>
      <Navbar loading={loading} setLoading={setLoading} navigationData={navigationData} />
      <HeroSection loading={loading} setLoading={setLoading} />
    </div>
  );
}
