"use client";

import * as React from "react";

import { cn } from "@/lib/utils";

import { toast } from "sonner";
import { useRouter } from "next/navigation";
import { ChevronDown, Loader, Music2, Upload, X } from "lucide-react";
import { analyzeAudio } from "@/lib/analyze-audio";
import { saveFeedback } from "@/lib/feedback-storage";
import { GENRE_OPTIONS, type GenreValue } from "@/lib/genres";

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

interface FileInputProps {
  forceHover?: boolean;
  onAnalyze?: (file: File) => void;
  loading?: boolean;
  setLoading?: (v: boolean) => void;
}

const MAX_UPLOAD_MB = 10;
const MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024;


const FileInput = ({ forceHover = false, onAnalyze, loading: loadingProp, setLoading: setLoadingProp }: FileInputProps) => {
  const [files, setFiles] = React.useState<File[]>([]);
  const [internalLoading, setInternalLoading] = React.useState(false);
  const [genre, setGenre] = React.useState<GenreValue>("pop");
  const analyzingRef = React.useRef(false);

  const loading = loadingProp !== undefined ? loadingProp : internalLoading;
  const setLoading = setLoadingProp || setInternalLoading;
  
  const router = useRouter();

  const handleFileChange = async (newFiles: File[]) => {
    if (analyzingRef.current) {
      return;
    }

    if (newFiles.length > 0) {
      const file = newFiles[0];

      setFiles(newFiles);
      analyzingRef.current = true;
      setLoading(true);
      try {
        if (onAnalyze) {
          await onAnalyze(file);
        } else {
          const result = await analyzeAudio(file, genre);
          const feedbackId = saveFeedback(result);
          router.replace(`/feedback/${feedbackId}`);
        }
      } catch (error: unknown) {
        const message = error instanceof Error ? error.message : 'Unknown error';
        toast.error('Error analyzing audio', {
          description: message,
        });
      } finally {
        analyzingRef.current = false;
        setLoading(false);
      }
    } else {
      setFiles([]);
    }
  };

  return (
    <>
      <div className="w-full max-w-md mb-4">
        <label
          htmlFor="genre-select"
          className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.16em] text-black/60"
        >
          <Music2 className="size-4 text-teal-500" />
          Music genre
        </label>
        <div
          className={cn(
            "relative rounded-lg border border-black/10 bg-white shadow-sm transition-all",
            "focus-within:border-teal-500 focus-within:ring-2 focus-within:ring-teal-500/20",
            loading && "opacity-60"
          )}
        >
          <select
            id="genre-select"
            className="h-12 w-full appearance-none rounded-lg bg-transparent px-4 pr-11 text-sm font-semibold text-black outline-none cursor-pointer disabled:cursor-not-allowed"
            value={genre}
            onChange={e => setGenre(e.target.value as GenreValue)}
            disabled={loading}
          >
            {GENRE_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
          <ChevronDown className="pointer-events-none absolute right-4 top-1/2 size-4 -translate-y-1/2 text-black/45" />
        </div>
      </div>
      {loading && (
        <div className="w-full flex justify-center items-center mb-4">
          <Loader className="size-4 animate-spin" />
          <span className="text-teal-600 font-medium animate-pulse">Analyzing audio, please wait...</span>
        </div>
      )}
      <FileUpload
        maxFiles={1}
        maxSize={MAX_UPLOAD_BYTES}
        accept=".wav,.mp3,audio/wav,audio/mpeg,audio/mp3"
        className={cn(
          "w-full max-w-md h-full text-black hover:bg-teal-500 hover:text-white transition-colors rounded-lg cursor-pointer",
          forceHover && "bg-teal-500 text-white"
        )}
        value={files}
        onValueChange={handleFileChange}
        onFileReject={(file, message) => {
          setFiles([]);
          let errorMsg = message;
          if (message.toLowerCase().includes('file type')) {
            errorMsg = 'Only WAV or MP3 files are allowed.';
          } else if (message.toLowerCase().includes('file size')) {
            errorMsg = `File size must be ${MAX_UPLOAD_MB}MB or less.`;
          }
          toast.error('File rejected', {
            description: `"${file.name.length > 20 ? file.name.slice(0, 20) + '...' : file.name}" - ${errorMsg}`,
          });
        }}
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
              Or click to browse (max 1 file, up to {MAX_UPLOAD_MB}MB)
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
