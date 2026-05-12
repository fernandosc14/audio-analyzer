"use client";

import { useRef, useState } from "react";

import FileInput from "@/components/file-input";

interface HeroSectionProps {
  loading: boolean;
  setLoading?: (v: boolean) => void;
}

const HeroSection = ({ loading, setLoading }: HeroSectionProps) => {
  const [fileInputHover, setFileInputHover] = useState(false);
  const fileInputRef = useRef<HTMLDivElement | null>(null);

  const handleTryItNow = () => {
    setFileInputHover(true);
    fileInputRef.current?.scrollIntoView({ behavior: "smooth", block: "center" });
    setTimeout(() => setFileInputHover(false), 1200);
  };

  return (
    <section className="min-h-[80vh] w-full bg-[#f8f8f8] flex items-center justify-center">
      <div className="max-w-7xl w-full mx-auto flex flex-col md:flex-row items-center justify-between gap-12 px-6 py-16">
        
        <div className="flex-1 text-black max-w-xl">
          <div className="mb-2 flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-teal-200 inline-block"></span>
            <span className="text-base font-semibold opacity-80">Audio Mix Analyzer</span>
          </div>
          <h1 className="text-4xl md:text-5xl font-extrabold mb-4 leading-tight">
            AI Mix Analyzer & Mastering Checker
          </h1>
          <p className="mb-2 text-lg">
            <span className="font-bold"> Audio Mix Analyzer</span> a powerful AI-driven tool that analyzes your audio mixes and provides detailed insights and recommendations to help you achieve a professional sound.
          </p>
          <p className="mb-6 text-base opacity-90">
            Audio Mix Analyzer gives you detailed insights into your mix, including frequency balance, dynamic range, stereo width, and more. It also provides actionable recommendations to help you achieve a professional sound.
          </p>
          <button
            className="bg-teal-500 hover:bg-teal-400 text-white font-semibold px-6 py-3 rounded-full shadow transition mb-8 md:mb-12 cursor-pointer"
            onClick={handleTryItNow}
          >
            Try it now
          </button>
        </div>
        
        <div className="flex-1 flex items-center justify-center">
          <div
            ref={fileInputRef}
            className="w-full max-w-md min-h-[340px] bg-white/10 border-2 border-dashed border-white/30 rounded-2xl flex flex-col items-center justify-center p-8 backdrop-blur-sm"
          >
            <FileInput forceHover={fileInputHover} loading={loading} setLoading={setLoading} />
            <div className="mt-4 text-black/40 text-center text-sm">
              WAV or MP3
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default HeroSection;
