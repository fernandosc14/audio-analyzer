"use client";

import * as React from "react";
import { toast } from "sonner";
import { Loader, Upload, X } from "lucide-react";
import { analyzeAudio } from "@/lib/analyze-audio";
import { saveFeedback } from "@/lib/feedback-storage";
import { useRouter } from "next/navigation";
import { cn } from "@/lib/utils";

import { Button } from "@/components/ui/button";
import {
  FileUpload,
  FileUploadDropzone,
  FileUploadItem,
  FileUploadItemDelete,
  FileUploadItemMetadata,
  FileUploadItemPreview,
  FileUploadList,
  FileUploadTrigger,
} from "@/components/ui/file-upload";

export const title = "Basic Dropzone";


interface FileInputProps {
  forceHover?: boolean;
  onAnalyze?: (file: File) => void;
}

const FileInput = ({ forceHover = false, onAnalyze }: FileInputProps) => {
  const [files, setFiles] = React.useState<File[]>([]);
  const [loading, setLoading] = React.useState(false);
  const router = useRouter();

  const handleFileChange = async (newFiles: File[]) => {
    setFiles(newFiles);
    if (newFiles.length > 0) {
      setLoading(true);
      try {
        const result = await analyzeAudio(newFiles[0]);
        const feedbackId = saveFeedback(result);
        router.replace(`/feedback/${feedbackId}`);
      } catch (error: any) {
        toast('Error analyzing audio', {
          description: error.message || 'Unknown error',
        });
      } finally {
        setLoading(false);
      }
    }
    if (newFiles.length > 0 && onAnalyze) {
      onAnalyze(newFiles[0]);
    }
  };

  const onFileReject = React.useCallback((file: File, message: string) => {
    toast(message, {
      description: `"${file.name.length > 20 ? `${file.name.slice(0, 20)}...` : file.name}" has been rejected`,
    });
  }, []);

  return (
    <>
      {loading && (
        <div className="w-full flex justify-center items-center mb-4">
          <Loader className="size-4 animate-spin" />
          <span className="text-teal-600 font-medium animate-pulse">Analyzing audio, please wait...</span>
        </div>
      )}
      <FileUpload
        maxFiles={1}
        maxSize={20 * 1024 * 1024}
        className={cn(
          "w-full max-w-md h-full text-black hover:bg-teal-500 hover:text-white transition-colors rounded-lg cursor-pointer",
          forceHover && "bg-teal-500 text-white"
        )}
        value={files}
        onValueChange={handleFileChange}
        onFileReject={onFileReject}
        multiple={false}
        disabled={loading}
      >
        <FileUploadDropzone
          aria-disabled={loading}
          data-disabled={loading ? "" : undefined}
        >
          <div className="flex flex-col items-center gap-1 text-center">
            <div className="flex items-center justify-center rounded-full border p-2.5">
              <Upload className="size-6" />
            </div>
            <p className="text-sm font-medium">Drag & drop files here</p>
            <p className="text-xs">
              Or click to browse (max 1 file, up to 20MB)
            </p>
          </div>
          <FileUploadTrigger asChild>
            <Button variant="outline" size="sm" className="mt-2 w-fit text-muted-foreground">
              Browse files
            </Button>
          </FileUploadTrigger>
        </FileUploadDropzone>
        <FileUploadList
          aria-disabled={loading}
          data-disabled={loading ? "" : undefined}
        >
          {files.map((file, index) => (
            <FileUploadItem key={index} value={file}>
              <FileUploadItemPreview />
              <FileUploadItemMetadata />
              <FileUploadItemDelete asChild>
                <Button 
                  variant="ghost" 
                  size="icon" 
                  className="size-7"
                  disabled={loading}
                >
                  <X className="size-4" />
                </Button>
              </FileUploadItemDelete>
            </FileUploadItem>
          ))}
        </FileUploadList>
      </FileUpload>
    </>
  );
};

export default FileInput;
