"use client";

import * as React from "react";

import { cn } from "@/lib/utils";

import { toast } from "sonner";
import { useRouter } from "next/navigation";
import { Loader, Upload, X } from "lucide-react";
import { analyzeAudio } from "@/lib/analyze-audio";
import { saveFeedback } from "@/lib/feedback-storage";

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


const FileInput = ({ forceHover = false, onAnalyze, loading: loadingProp, setLoading: setLoadingProp }: FileInputProps) => {
  const [files, setFiles] = React.useState<File[]>([]);
  const [internalLoading, setInternalLoading] = React.useState(false);
  const [genre, setGenre] = React.useState<string>("");

  const loading = loadingProp !== undefined ? loadingProp : internalLoading;
  const setLoading = setLoadingProp || setInternalLoading;
  
  const router = useRouter();

  const handleFileChange = async (newFiles: File[]) => {
    if (newFiles.length > 0) {
      const file = newFiles[0];

      setFiles(newFiles);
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
        setLoading(false);
      }
    } else {
      setFiles([]);
    }
  };

  return (
    <>
      <div className="w-full max-w-md mb-4">
        <label htmlFor="genre-select" className="block text-sm font-medium mb-1">Gênero musical</label>
        <select
          id="genre-select"
          className="w-full border rounded px-2 py-1"
          value={genre}
          onChange={e => setGenre(e.target.value)}
          disabled={loading}
        >
          <option value="">Selecione o gênero</option>
          <option value="pop">Pop</option>
          <option value="rock">Rock</option>
          <option value="hiphop">Hip-Hop</option>
          <option value="eletronica">Eletrônica</option>
          <option value="jazz">Jazz</option>
          <option value="classica">Clássica</option>
          <option value="sertanejo">Sertanejo</option>
          <option value="funk">Funk</option>
          <option value="dubstep">Dubstep</option>
          <option value="outro">Outro</option>
        </select>
      </div>
      {loading && (
        <div className="w-full flex justify-center items-center mb-4">
          <Loader className="size-4 animate-spin" />
          <span className="text-teal-600 font-medium animate-pulse">Analyzing audio, please wait...</span>
        </div>
      )}
      <FileUpload
        maxFiles={1}
        maxSize={20 * 1024 * 1024}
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
            errorMsg = 'File size must be 20MB or less.';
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
