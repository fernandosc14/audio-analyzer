"use client";

import * as React from "react";
import { useParams } from "next/navigation";
import { getFeedback } from "@/lib/feedback-storage";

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
    <div className="min-h-screen flex flex-col items-center justify-center gap-8 p-4">
      <h1 className="text-2xl font-bold">Feedback Page</h1>
      {feedback ? (
        <div className="w-full max-w-xl bg-white rounded-lg shadow p-6 mt-4">
          <h2 className="text-lg font-semibold mb-2">Analysis Result</h2>
          {feedback.error ? (
            <div className="text-red-600">{feedback.error}</div>
          ) : (
            <pre className="whitespace-pre-wrap break-words text-sm text-gray-800">{JSON.stringify(feedback, null, 2)}</pre>
          )}
        </div>
      ) : (
        <div className="text-gray-500">No feedback found for this ID.</div>
      )}
    </div>
  );
};

export default FeedbackPage;
