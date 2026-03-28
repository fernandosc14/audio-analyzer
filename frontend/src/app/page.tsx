import FileInput from "@/components/file-input";
import Navbar from "@/components/navbar";
import Header from "@/components/header";
import HeroSection from "@/components/hero-section";
import { navigationData } from "@/navigationData";

export default function Home() {
  return (
    <div>
      <Navbar navigationData={navigationData} />
      <HeroSection />
    </div>
  );
}
