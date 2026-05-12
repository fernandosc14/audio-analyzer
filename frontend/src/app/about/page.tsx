"use client";

import Navbar from "@/components/navbar";
import { navigationData } from "@/navigationData";

export default function AboutPage() {
  return (
    <>
      <Navbar navigationData={navigationData} />
      <main className="max-w-2xl mx-auto py-16 px-4">
        <h1 className="text-3xl font-bold mb-8 text-center">About Audio Mix Analyzer</h1>
        <div className="bg-white rounded-xl shadow p-8 flex flex-col gap-6">
          <p>
            <b>Audio Mix Analyzer</b> is an AI-powered tool designed to help music creators, producers, and engineers achieve professional-sounding mixes. Our platform analyzes your audio tracks and provides actionable feedback on frequency balance, dynamics, stereo width, and more.
          </p>
          <p>
            Our mission is to make high-quality audio analysis accessible to everyone, from bedroom producers to industry professionals. With cutting-edge technology and a user-friendly interface, we aim to empower you to make better music, faster.
          </p>
          <div>
            <b>Key Features:</b>
            <ul className="list-disc ml-6 mt-2">
              <li>Objective AI mix and mastering feedback</li>
              <li>Support for WAV, FLAC, and MP3 files</li>
              <li>Fast, secure, and private analysis</li>
              <li>Actionable recommendations for improvement</li>
              <li>No training on your music - your files remain yours</li>
            </ul>
          </div>
          <p>
            Whether you&apos;re preparing your track for streaming, distribution, or personal satisfaction, Audio Mix Analyzer is here to help you sound your best.
          </p>
        </div>
      </main>
    </>
  );
}
