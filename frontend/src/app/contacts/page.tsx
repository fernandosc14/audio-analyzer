"use client";

import Navbar from "@/components/navbar";
import { navigationData } from "@/navigationData";

export default function ContactsPage() {
  return (
    <>
      <Navbar navigationData={navigationData} />
      <main className="max-w-2xl mx-auto py-16 px-4">
        <h1 className="text-3xl font-bold mb-8 text-center">Contact Us</h1>
        <div className="bg-white rounded-xl shadow p-8 flex flex-col gap-6">
          <div>
            <h2 className="text-xl font-semibold mb-2">Email</h2>
            <a href="mailto:info@audiomixanalyzer.com" className="text-teal-600 hover:underline">info@audiomixanalyzer.com</a>
          </div>
          <div>
            <h2 className="text-xl font-semibold mb-2">Support</h2>
            <a href="mailto:support@audiomixanalyzer.com" className="text-teal-600 hover:underline">support@audiomixanalyzer.com</a>
          </div>
          <div>
            <h2 className="text-xl font-semibold mb-2">Social</h2>
            <div className="flex gap-4">
              <a href="#" className="text-teal-600 hover:underline">Twitter</a>
              <a href="#" className="text-teal-600 hover:underline">Instagram</a>
              <a href="#" className="text-teal-600 hover:underline">LinkedIn</a>
            </div>
          </div>
        </div>
      </main>
    </>
  );
}
