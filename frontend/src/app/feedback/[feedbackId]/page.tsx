"use client";

import * as React from "react";
import { useParams } from "next/navigation";
import { getFeedback } from "@/lib/feedback-storage";
import { fixAudio, downloadFileFromUrl } from "@/lib/fix-audio";
import { toast } from "sonner";
import Navbar from "@/components/navbar";
import { Accordion, AccordionItem, AccordionTrigger, AccordionContent } from "@/components/ui/accordion";
import { navigationData } from "@/navigationData";
import type { AnalysisFeedback, AudioIssue, AudioSuggestion } from "@/lib/types";

const FeedbackPage = () => {
  const params = useParams();
  const feedbackId = params?.feedbackId as string;
  const [feedback, setFeedback] = React.useState<AnalysisFeedback | null>(null);
  const [fixing, setFixing] = React.useState(false);
  

  React.useEffect(() => {
    if (feedbackId) {
      const data = getFeedback(feedbackId);
      setFeedback(data);
    }
  }, [feedbackId]);

  const getDownloadUrl = (path: string) => {
    if (path.startsWith('/')) {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';
      return apiUrl + path;
    }
    return path;
  };

  const applyFix = async (input: File | { sourcePath: string }, downloadAfter = false) => {
    const currentFeedback = feedback;
    if (!currentFeedback) return;

    toast('Processing auto-fix...');
    setFixing(true);
    try {
      const result = await fixAudio(input, currentFeedback.genre || "");
      const updated = {
        ...currentFeedback,
        fixed_path: result.fixed_path,
        fixed_analysis: result.fixed_analysis,
        fixed_score: result.fixed_score,
        applied_fixes: result.applied_fixes,
        issues: (result.issues as AudioIssue[] | undefined) || currentFeedback.issues,
        fixed_issues: result.fixed_issues,
      };
      localStorage.setItem(`feedback_${feedbackId}`, JSON.stringify(updated));
      setFeedback(updated);
      toast('Auto-fix complete');
      if (downloadAfter && result.fixed_path) {
        await downloadFileFromUrl(getDownloadUrl(result.fixed_path));
      }
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Auto-fix failed';
      toast.error?.(message);
    } finally {
      setFixing(false);
    }
  };

  

  const handleCorrectedDownload = async () => {
    if (!feedback) return;
    if (feedback.fixed_path) {
      setFixing(true);
      try {
        await downloadFileFromUrl(getDownloadUrl(feedback.fixed_path));
      } catch (err: unknown) {
        const message = err instanceof Error ? err.message : 'Download failed';
        toast.error?.(message);
      } finally {
        setFixing(false);
      }
      return;
    }

    if (feedback.source_path) {
      await applyFix({ sourcePath: feedback.source_path }, true);
    } else {
      toast.error?.('No source file available for automatic correction');
    }
  };

  const scoreValue = feedback?.score;
  const showCorrectionDownload = scoreValue !== undefined && scoreValue < 85;
  const fixedScoreValue = feedback?.fixed_score;
  const suggestions = feedback?.suggestions || feedback?.ai_suggestions || [];
  const suggestionsSource = feedback?.suggestions_source;
  const suggestionsSourceLabel =
    suggestionsSource === "groq"
      ? "AI suggestions"
      : suggestionsSource === "rules"
        ? "Rule-based suggestions"
        : null;
  const scoreLabel =
    scoreValue === undefined
      ? '--'
      : scoreValue >= 80
        ? 'Excellent'
        : scoreValue >= 60
          ? 'Good'
          : scoreValue >= 40
            ? 'Needs Improvement'
            : 'Poor';

  const [showMetricsDetails, setShowMetricsDetails] = React.useState(false);

  const metricEntries: [string, unknown][] = feedback && feedback.metrics && typeof feedback.metrics === 'object'
    ? Object.entries(feedback.metrics)
    : [];

  const preferredKeys = ['loudness', 'clipping', 'dynamics', 'stereo', 'issues'];
  let mainMetricEntries = metricEntries.filter(([k]) =>
    preferredKeys.some(pk => k.toLowerCase().includes(pk))
  );
  if (mainMetricEntries.length < 4) {
    const needed = 4 - mainMetricEntries.length;
    const others = metricEntries.filter(([k]) => !mainMetricEntries.find(([mk]) => mk === k)).slice(0, needed);
    mainMetricEntries = mainMetricEntries.concat(others);
  }
  const otherMetricEntries = metricEntries.filter(([k]) => !mainMetricEntries.find(([mk]) => mk === k));

  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      <Navbar navigationData={navigationData} loading={fixing} />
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
                    {scoreLabel}
                  </div>
                </section>

                {/* ISSUES */}
                <section className="pb-2 border-b border-gray-100">
                  <div className="font-bold text-gray-600 tracking-widest text-xs mb-2 uppercase">ISSUES</div>
                  {Array.isArray(feedback.issues) && feedback.issues.length > 0 ? (
                    <ul className="list-none pl-0 space-y-2">
                      {feedback.issues.map((issue: AudioIssue, idx: number) => (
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
                  <div className="mb-2 flex flex-wrap items-center gap-2">
                    <div className="font-bold text-gray-600 tracking-widest text-xs uppercase">SUGGESTIONS</div>
                    {suggestionsSourceLabel && (
                      <span
                        className={
                          "rounded-full px-2 py-0.5 text-xs font-semibold " +
                          (suggestionsSource === "groq"
                            ? "bg-emerald-50 text-emerald-700"
                            : "bg-gray-100 text-gray-600")
                        }
                      >
                        {suggestionsSourceLabel}
                      </span>
                    )}
                  </div>
                  {suggestions.length > 0 ? (
                    <Accordion type="multiple" className="w-full">
                      {suggestions.map((item: AudioSuggestion, idx: number) => {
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
                  {metricEntries.length > 0 ? (
                    <>
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-8 gap-y-2 text-base">
                        {mainMetricEntries.map(([key, value]) => (
                          <div key={key} className="flex justify-between items-center bg-gray-50 rounded px-3 py-2">
                            <span className="font-medium text-gray-600">{key.replace(/_/g, ' ')}:</span>
                            <span className="text-gray-800 font-semibold">
                              {typeof value === 'number' ? (value as number).toFixed(2) : String(value)}
                            </span>
                          </div>
                        ))}
                      </div>
                      {otherMetricEntries.length > 0 && (
                        <div className="mt-3">
                          <button
                            className="text-sm underline cursor-pointer text-gray-600"
                            onClick={() => setShowMetricsDetails(s => !s)}
                          >
                            {showMetricsDetails ? 'Hide details' : `Show details (${otherMetricEntries.length})`}
                          </button>
                          {showMetricsDetails && (
                            <div className="mt-2 grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm text-gray-700">
                              {otherMetricEntries.map(([key, value]) => (
                                <div key={key} className="flex justify-between items-center bg-gray-50 rounded px-3 py-2">
                                  <span className="text-gray-600">{key.replace(/_/g, ' ')}:</span>
                                  <span className="font-semibold">{typeof value === 'number' ? (value as number).toFixed(2) : String(value)}</span>
                                </div>
                              ))}
                            </div>
                          )}
                        </div>
                      )}
                    </>
                  ) : (
                    <span className="text-gray-400">No metrics available.</span>
                  )}
                </section>
                {showCorrectionDownload && (
                  <>
                    <section className="pt-4 pb-2 border-t border-gray-100">
                      <div className="font-bold text-gray-600 tracking-widest text-xs mb-2 uppercase">AUTOMATIC CORRECTION</div>
                      <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
                        <button
                          className="px-4 py-2 bg-blue-600 text-white rounded-md disabled:cursor-not-allowed disabled:opacity-60 cursor-pointer hover:bg-blue-700 transition"
                          onClick={handleCorrectedDownload}
                          disabled={fixing}
                        >
                          {fixing ? 'Preparing...' : 'Apply / Download'}
                        </button>
                      </div>
                    </section>

                    <section className="pt-4">
                      <div className="font-bold text-gray-600 tracking-widest text-xs mb-2 uppercase">COMPARISON: ORIGINAL vs CORRECTED</div>
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                        <div className="bg-gray-50 rounded p-3">
                          <div className="text-sm font-semibold text-gray-700 mb-2">Original</div>
                          <div className="text-sm text-gray-600">Score: <span className="font-semibold text-gray-900">{scoreValue ?? '--'}</span></div>
                          <div className="mt-3">
                            {feedback?.source_path ? (
                              <div className="text-sm font-medium text-gray-700">Original file available</div>
                            ) : (
                              <div className="text-sm text-gray-400">No original file</div>
                            )}
                          </div>
                        </div>

                        <div className="bg-gray-50 rounded p-3">
                          <div className="text-sm font-semibold text-gray-700 mb-2">Corrected</div>
                          <div className="text-sm text-gray-600">Score: <span className={fixedScoreValue !== undefined && fixedScoreValue >= scoreValue ? 'font-semibold text-green-700' : 'font-semibold text-red-700'}>{fixedScoreValue ?? '--'}</span></div>
                          <div className="mt-3 flex gap-2">
                            {feedback?.fixed_path ? (
                              <a
                                href={getDownloadUrl(feedback.fixed_path)}
                                className="px-3 py-2 bg-white border rounded text-sm text-gray-700"
                              >
                                Download corrected
                              </a>
                            ) : (
                              <button className="px-3 py-2 bg-white border rounded text-sm text-gray-400" disabled>
                                No corrected file
                              </button>
                            )}
                          </div>
                        </div>
                      </div>
                    </section>
                  </>
                )}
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
