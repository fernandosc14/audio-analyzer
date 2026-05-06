"use client";

import * as React from "react";
import { useParams } from "next/navigation";
import { getFeedback } from "@/lib/feedback-storage";
import Navbar from "@/components/navbar";
import { Accordion, AccordionItem, AccordionTrigger, AccordionContent } from "@/components/ui/accordion";
import { navigationData } from "@/navigationData";

const FeedbackPage = () => {
  const params = useParams();
  const feedbackId = params?.feedbackId as string;
  const [feedback, setFeedback] = React.useState<any>(null);

  React.useEffect(() => {
    if (feedbackId) {
      const data = getFeedback(feedbackId);
      setFeedback(data);
    }
  }, [feedbackId]);

  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      <Navbar navigationData={navigationData} loading={false} />
      <main className="flex-1 w-full flex flex-col items-center gap-8 p-4">
        {feedback ? (
          <div className="w-full max-w-5xl bg-white rounded-2xl shadow-lg p-10 flex flex-col gap-10 border border-gray-200">
            {feedback.error ? (
              <div className="text-red-600">{feedback.error}</div>
            ) : (
              <>
                {/* SCORE */}
                <section className="flex flex-col items-center gap-2 pb-2 border-b border-gray-100">
                  <div className="font-bold text-gray-600 tracking-widest text-xs mb-1 uppercase">SCORE</div>
                  <div className="text-5xl font-extrabold text-blue-700 drop-shadow-sm">
                    {feedback.score ?? '--'}<span className="text-lg font-normal text-gray-400">/100</span>
                  </div>
                  <div className="text-base font-semibold mt-1 px-3 py-1 rounded-full bg-blue-50 text-blue-700">
                    {feedback.score >= 80 ? 'Excellent' : feedback.score >= 60 ? 'Good' : feedback.score >= 40 ? 'Needs Improvement' : 'Poor'}
                  </div>
                </section>

                {/* ISSUES */}
                <section className="pb-2 border-b border-gray-100">
                  <div className="font-bold text-gray-600 tracking-widest text-xs mb-2 uppercase">ISSUES</div>
                  {Array.isArray(feedback.issues) && feedback.issues.length > 0 ? (
                    <ul className="list-none pl-0 space-y-2">
                      {feedback.issues.map((issue: any, idx: number) => (
                        <li key={idx} className="flex items-center gap-3 bg-gray-50 rounded px-3 py-2">
                          <span className="text-lg">
                            {issue.severity === 'high' ? '🔴' : issue.severity === 'medium' ? '🟡' : '🟢'}
                          </span>
                          <span className="text-gray-700 font-medium">
                            {issue.message || issue.description || JSON.stringify(issue)}
                          </span>
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <span className="text-gray-400">No issues detected.</span>
                  )}
                </section>

                {/* SUGGESTIONS */}
                <section className="pb-2 border-b border-gray-100">
                  <div className="font-bold text-gray-600 tracking-widest text-xs mb-2 uppercase">SUGGESTIONS</div>
                  {Array.isArray(feedback.ai_suggestions) && feedback.ai_suggestions.length > 0 ? (
                    <Accordion type="multiple" className="w-full">
                      {feedback.ai_suggestions.map((item: any, idx: number) => {
                        const isObj = typeof item === 'object' && item !== null;
                        const title = isObj ? item.title || (String(item.text || '')).slice(0, 80) : String(item).slice(0, 80);
                        const text = isObj ? item.text || String(item.title || '') : String(item);
                        return (
                          <AccordionItem key={idx} value={`sugg-${idx}`}>
                            <AccordionTrigger>
                              {title.length > 80 ? `${title.slice(0, 80).trim()}…` : title}
                            </AccordionTrigger>
                            <AccordionContent>
                              <p className="text-gray-700">{text}</p>
                            </AccordionContent>
                          </AccordionItem>
                        );
                      })}
                    </Accordion>
                  ) : (
                    <span className="text-gray-400">No suggestions available.</span>
                  )}
                </section>

                {/* METRICS */}
                <section>
                  <div className="font-bold text-gray-600 tracking-widest text-xs mb-2 uppercase">METRICS</div>
                  {feedback.metrics && typeof feedback.metrics === 'object' ? (
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-8 gap-y-2 text-base">
                      {Object.entries(feedback.metrics).map(([key, value]) => (
                        <div key={key} className="flex justify-between items-center bg-gray-50 rounded px-3 py-2">
                          <span className="font-medium text-gray-600">{key.replace(/_/g, ' ')}:</span>
                          <span className="text-gray-800 font-semibold">
                            {typeof value === 'number' ? value.toFixed(2) : String(value)}
                          </span>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <span className="text-gray-400">No metrics available.</span>
                  )}
                </section>
              </>
            )}
          </div>
        ) : (
          <div className="text-gray-500">No feedback found for this ID.</div>
        )}
      </main>
    </div>
  );
};

export default FeedbackPage;
