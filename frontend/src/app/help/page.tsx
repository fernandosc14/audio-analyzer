"use client";

import Navbar from "@/components/navbar";
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion";
import { navigationData } from "@/navigationData";

export default function HelpPage() {
  return (
    <>
      <Navbar navigationData={navigationData} />
      <main className="max-w-2xl mx-auto py-16 px-4">
        <h1 className="text-3xl font-bold mb-8 text-center">Help & FAQ</h1>
        <Accordion type="single" collapsible className="w-full">
          <AccordionItem value="item-1">
            <AccordionTrigger>How do I upload a file?</AccordionTrigger>
            <AccordionContent>
              Click the <b>Try it now</b> button or the upload area, select your audio file (WAV, FLAC, or MP3), and wait for the analysis to complete.
            </AccordionContent>
          </AccordionItem>
          <AccordionItem value="item-2">
            <AccordionTrigger>Which audio formats are supported?</AccordionTrigger>
            <AccordionContent>
              We support WAV and MP3 files up to 20MB.
            </AccordionContent>
          </AccordionItem>
          <AccordionItem value="item-3">
            <AccordionTrigger>Are my files stored?</AccordionTrigger>
            <AccordionContent>
              Uploaded files are stored temporarily so you can generate and download a corrected version without uploading again.
            </AccordionContent>
          </AccordionItem>
          <AccordionItem value="item-4">
            <AccordionTrigger>How does the mix analysis work?</AccordionTrigger>
            <AccordionContent>
              We use artificial intelligence to evaluate frequency balance, dynamics, stereo width, and other technical aspects of your audio.
            </AccordionContent>
          </AccordionItem>
        </Accordion>
      </main>
    </>
  );
}
