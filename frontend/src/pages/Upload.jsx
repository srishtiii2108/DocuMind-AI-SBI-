import { useRef, useState } from "react";
import { motion } from "framer-motion";
import { Document, Page, pdfjs } from "react-pdf";

import {
  UploadCloud,
  FileText,
  X,
  Sparkles,
  ShieldCheck,
  FileCheck2,
  ArrowRight,
  AlertCircle,
  ChevronLeft,
  ChevronRight,
  ZoomIn,
  ZoomOut,
  Loader2,
  Download,
  CheckCircle2,
  Table2,
} from "lucide-react";

import "react-pdf/dist/Page/AnnotationLayer.css";
import "react-pdf/dist/Page/TextLayer.css";

pdfjs.GlobalWorkerOptions.workerSrc = new URL(
  "pdfjs-dist/build/pdf.worker.min.mjs",
  import.meta.url
).toString();

export default function Upload() {
  const fileInputRef = useRef(null);

  const [file, setFile] = useState(null);
  const [useGenAI, setUseGenAI] = useState(false);
  const [error, setError] = useState("");
  const [isDragging, setIsDragging] = useState(false);

  const [numPages, setNumPages] = useState(null);
  const [pageNumber, setPageNumber] = useState(1);
  const [scale, setScale] = useState(1);
  const [previewError, setPreviewError] = useState("");

  // Backend processing states
  const [isProcessing, setIsProcessing] = useState(false);
  const [processingResult, setProcessingResult] = useState(null);

  const handleFile = (selectedFile) => {
    setError("");
    setPreviewError("");
    setProcessingResult(null);
    setNumPages(null);
    setPageNumber(1);
    setScale(1);

    if (!selectedFile) return;

    if (
      selectedFile.type !== "application/pdf" &&
      !selectedFile.name.toLowerCase().endsWith(".pdf")
    ) {
      setFile(null);
      setError("Please select a valid PDF document.");
      return;
    }

    if (selectedFile.size === 0) {
      setFile(null);
      setError("This file is empty. Please select another PDF.");
      return;
    }

    if (selectedFile.size > 50 * 1024 * 1024) {
      setFile(null);
      setError("File size must be less than 50 MB.");
      return;
    }

    setFile(selectedFile);
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setIsDragging(false);
    handleFile(event.dataTransfer.files[0]);
  };

  const removeFile = () => {
    setFile(null);
    setError("");
    setPreviewError("");
    setProcessingResult(null);
    setNumPages(null);
    setPageNumber(1);
    setScale(1);

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const formatSize = (bytes) => {
    return bytes < 1024 * 1024
      ? `${(bytes / 1024).toFixed(1)} KB`
      : `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  };

  const onDocumentLoadSuccess = ({ numPages }) => {
    setNumPages(numPages);
    setPageNumber(1);
    setPreviewError("");
  };

  const onDocumentLoadError = () => {
    setPreviewError(
      "Unable to preview this PDF. Please check whether the file is valid."
    );
  };

  // Process PDF using FastAPI
  const handleProcess = async () => {
    if (!file || isProcessing) return;

    setError("");
    setProcessingResult(null);
    setIsProcessing(true);

    try {
      const formData = new FormData();

      formData.append("file", file);
      formData.append("use_genai", String(useGenAI));

      const response = await fetch("/api/process-pdf", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "PDF processing failed."
        );
      }

      setProcessingResult(data);
    } catch (err) {
      setError(
        err.message || "Unable to process PDF. Please try again."
      );
    } finally {
      setIsProcessing(false);
    }
  };

    // Download generated Excel, JSON or Markdown file
  const handleDownload = (format) => {
    const endpoint = processingResult?.downloads?.[format];

    if (!endpoint) {
      setError(`${format} download is not available.`);
      return;
    }

    const fileNames = {
      excel: "reconstructed_tables.xlsx",
      json: "document.json",
      markdown: "document.md",
    };

    const link = document.createElement("a");

    link.href = `/api${endpoint}`;
    link.download = fileNames[format];

    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  return (
    <>
      {/* Page Heading */}
      <motion.div
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        className="space-y-2"
      >
        <div className="flex items-center gap-2 text-sm text-purple-300">
          <Sparkles size={16} />
          Document Intelligence
        </div>

        <h1 className="text-3xl font-bold tracking-tight">
          Upload{" "}
          <span className="bg-gradient-to-r from-purple-300 to-pink-400 bg-clip-text text-transparent">
            Document
          </span>
        </h1>

        <p className="text-sm text-gray-400">
          Upload your PDF and let AI extract, reconstruct and validate complex tables.
        </p>
      </motion.div>

      {/* Upload Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="rounded-3xl border border-white/10 bg-[#151020] p-6 md:p-9"
      >
        <div className="mb-6">
          <h2 className="text-lg font-semibold">
            Select your document
          </h2>

          <p className="mt-1 text-sm text-gray-500">
            Choose a PDF from your device or drag it into the upload area.
          </p>
        </div>

        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,application/pdf"
          className="hidden"
          onChange={(event) => handleFile(event.target.files[0])}
        />
        {/* Upload Area */}
        {!file ? (
          <div
            onDragOver={(event) => {
              event.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={(event) => {
              if (!event.currentTarget.contains(event.relatedTarget)) {
                setIsDragging(false);
              }
            }}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            onKeyDown={(event) => {
              if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                fileInputRef.current?.click();
              }
            }}
            role="button"
            tabIndex={0}
            className={`flex min-h-72 cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-8 text-center transition-all duration-300 ${
              isDragging
                ? "border-pink-400 bg-pink-500/10"
                : "border-purple-500/30 bg-purple-500/[0.03] hover:border-pink-400/60 hover:bg-purple-500/[0.07]"
            }`}
          >
            <div className="mb-5 flex h-20 w-20 items-center justify-center rounded-3xl bg-gradient-to-br from-purple-600/20 to-pink-500/20 text-pink-300">
              <UploadCloud size={38} />
            </div>

            <h3 className="text-lg font-semibold">
              Drag & drop your PDF here
            </h3>

            <p className="mt-2 text-sm text-gray-500">
              or click to browse files from your device
            </p>

            <span className="mt-6 rounded-xl bg-gradient-to-r from-purple-600 to-pink-500 px-6 py-3 text-sm font-semibold shadow-lg shadow-purple-900/20">
              Browse Files
            </span>

            <p className="mt-5 text-xs text-gray-500">
              PDF format · Maximum file size 50 MB
            </p>
          </div>
        ) : (
          <div className="flex items-center justify-between gap-4 rounded-2xl border border-purple-500/30 bg-purple-500/10 p-5">
            <div className="flex min-w-0 items-center gap-4">
              <div className="rounded-xl bg-purple-500/20 p-3 text-purple-300">
                <FileText size={28} />
              </div>

              <div className="min-w-0">
                <p className="truncate text-sm font-semibold">
                  {file.name}
                </p>

                <p className="mt-1 text-xs text-gray-400">
                  PDF Document · {formatSize(file.size)}
                </p>

                <p className="mt-2 flex items-center gap-1 text-xs text-emerald-400">
                  <FileCheck2 size={13} />
                  File selected successfully
                </p>
              </div>
            </div>

            <button
              onClick={removeFile}
              disabled={isProcessing}
              className="rounded-lg p-2 text-gray-400 transition hover:bg-red-500/10 hover:text-red-400 disabled:opacity-40"
              aria-label="Remove selected file"
            >
              <X size={19} />
            </button>
          </div>
        )}

        {error && (
          <div className="mt-4 flex items-start gap-2 rounded-xl border border-red-500/20 bg-red-500/10 p-3 text-sm text-red-400">
            <AlertCircle size={17} className="mt-0.5 shrink-0" />
            {error}
          </div>
        )}

        {/* PDF Preview */}
        {file && (
          <motion.div
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-7 overflow-hidden rounded-2xl border border-purple-500/20 bg-[#0F0A1B]"
          >
            <div className="flex flex-col gap-4 border-b border-white/10 p-4 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h3 className="flex items-center gap-2 text-sm font-semibold">
                  <FileText size={17} className="text-purple-400" />
                  PDF Preview
                </h3>

                <p className="mt-1 text-xs text-gray-500">
                  Review your document before processing.
                </p>
              </div>

              {numPages && (
                <div className="flex flex-wrap items-center gap-2">
                  <button
                    onClick={() => setScale((prev) => Math.max(0.5, prev - 0.1))}
                    disabled={scale <= 0.5}
                    className="rounded-lg border border-white/10 p-2 text-gray-300 hover:bg-white/5 disabled:opacity-30"
                    aria-label="Zoom out"
                  >
                    <ZoomOut size={17} />
                  </button>

                  <span className="min-w-12 text-center text-xs text-gray-400">
                    {Math.round(scale * 100)}%
                  </span>

                  <button
                    onClick={() => setScale((prev) => Math.min(2, prev + 0.1))}
                    disabled={scale >= 2}
                    className="rounded-lg border border-white/10 p-2 text-gray-300 hover:bg-white/5 disabled:opacity-30"
                    aria-label="Zoom in"
                  >
                    <ZoomIn size={17} />
                  </button>
                </div>
              )}
            </div>

            <div className="flex min-h-80 flex-col items-center justify-center overflow-x-auto p-4">
              <Document
                file={file}
                onLoadSuccess={onDocumentLoadSuccess}
                onLoadError={onDocumentLoadError}
                loading={
                  <div className="flex items-center gap-3 py-16 text-sm text-purple-300">
                    <Loader2 size={20} className="animate-spin" />
                    Loading PDF preview...
                  </div>
                }
                error={
                  <p className="py-12 text-sm text-red-400">
                    Unable to load PDF preview.
                  </p>
                }
              >
                <Page
                  pageNumber={pageNumber}
                  scale={scale}
                  renderTextLayer
                  renderAnnotationLayer
                  className="overflow-hidden rounded-lg shadow-2xl"
                />
              </Document>

              {previewError && (
                <p className="mt-4 flex items-center gap-2 text-sm text-red-400">
                  <AlertCircle size={16} />
                  {previewError}
                </p>
              )}
            </div>

            {numPages && (
              <div className="flex items-center justify-between border-t border-white/10 px-4 py-4">
                <button
                  onClick={() => setPageNumber((prev) => Math.max(1, prev - 1))}
                  disabled={pageNumber <= 1}
                  className="flex items-center gap-2 rounded-lg border border-white/10 px-3 py-2 text-xs text-gray-300 hover:bg-white/5 disabled:cursor-not-allowed disabled:opacity-30"
                >
                  <ChevronLeft size={16} />
                  Previous
                </button>

                <span className="text-xs text-gray-400">
                  Page <span className="font-semibold text-white">{pageNumber}</span> of{" "}
                  <span className="font-semibold text-white">{numPages}</span>
                </span>

                <button
                  onClick={() =>
                    setPageNumber((prev) => Math.min(numPages, prev + 1))
                  }
                  disabled={pageNumber >= numPages}
                  className="flex items-center gap-2 rounded-lg border border-white/10 px-3 py-2 text-xs text-gray-300 hover:bg-white/5 disabled:cursor-not-allowed disabled:opacity-30"
                >
                  Next
                  <ChevronRight size={16} />
                </button>
              </div>
            )}
          </motion.div>
        )}

        {/* AI Option */}
        <div className="mt-7 rounded-2xl border border-white/10 bg-white/[0.02] p-5">
          <div className="flex items-center justify-between gap-4">
            <div className="flex items-start gap-3">
              <div className="rounded-xl bg-pink-500/10 p-3 text-pink-300">
                <Sparkles size={21} />
              </div>

              <div>
                <h3 className="text-sm font-semibold">
                  AI-powered reconstruction
                </h3>

                <p className="mt-1 text-xs leading-5 text-gray-500">
                  Enable GenAI to assist with semantic table relationships and complex reconstruction.
                </p>
              </div>
            </div>

            <button
              type="button"
              role="switch"
              aria-checked={useGenAI}
              disabled={isProcessing}
              onClick={() => setUseGenAI(!useGenAI)}
              className={`relative h-7 w-12 shrink-0 rounded-full transition ${
                useGenAI
                  ? "bg-gradient-to-r from-purple-600 to-pink-500"
                  : "bg-gray-700"
              } disabled:opacity-50`}
            >
              <span
                className={`absolute top-1 h-5 w-5 rounded-full bg-white shadow transition-all ${
                  useGenAI ? "left-6" : "left-1"
                }`}
              />
            </button>
          </div>

          <p className="mt-3 text-xs text-gray-500">
            {useGenAI
              ? "GenAI assistance enabled."
              : "GenAI is currently disabled."}
          </p>
        </div>

        {/* Process Button */}
        <button
  disabled={!file || isProcessing}
  onClick={handleProcess}
  className="mt-7 flex w-full items-center justify-center gap-3 rounded-xl bg-gradient-to-r from-purple-600 to-pink-500 px-6 py-4 text-sm font-semibold shadow-lg shadow-purple-900/20 transition hover:scale-[1.01] hover:shadow-pink-500/20 disabled:cursor-not-allowed disabled:opacity-40 disabled:hover:scale-100"
>
  {isProcessing ? (
    <>
      <Loader2 size={19} className="animate-spin" />
      Processing PDF...
    </>
  ) : (
    <>
      <Sparkles size={18} />
      Process Document
      <ArrowRight size={17} />
    </>
  )}
</button>

{/* Processing Results */}
{processingResult && (
  <motion.div
    initial={{ opacity: 0, y: 15 }}
    animate={{ opacity: 1, y: 0 }}
    className="mt-7 space-y-5 rounded-2xl border border-emerald-500/20 bg-emerald-500/[0.04] p-5"
  >
    {/* Success Header */}
    <div className="flex items-center gap-3">
      <CheckCircle2 className="text-emerald-400" size={24} />

      <div>
        <h3 className="font-semibold text-emerald-300">
          PDF processed successfully!
        </h3>

        <p className="mt-1 text-xs text-gray-400">
          {processingResult.file_name}
        </p>
      </div>
    </div>

    {/* Processing Statistics */}
    <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
      {[
        {
          label: "Native Tables",
          value: processingResult.native_tables,
        },
        {
          label: "OCR Tables",
          value: processingResult.ocr_tables,
        },
        {
          label: "Extracted",
          value: processingResult.total_extracted_tables,
        },
        {
          label: "Reconstructed",
          value: processingResult.total_reconstructed_groups,
        },
      ].map((item) => (
        <div
          key={item.label}
          className="rounded-xl border border-white/10 bg-white/[0.03] p-4"
        >
          <p className="text-xs text-gray-400">{item.label}</p>

          <p className="mt-2 text-2xl font-bold text-white">
            {item.value ?? 0}
          </p>
        </div>
      ))}
    </div>

    {/* Validation Information */}
    <div className="flex flex-wrap items-center gap-3 text-xs text-gray-400">
      <Table2 size={16} className="text-purple-300" />

      {processingResult.validation_results?.length ?? 0} validation
      result(s) received

      <span>
        GenAI: {processingResult.genai_enabled ? "Enabled" : "Disabled"}
      </span>
    </div>

    {/* Download Options */}
    <div>
      <p className="mb-3 text-sm font-medium text-gray-300">
        Download your processed document
      </p>

      <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
        {/* Excel Download */}
        <button
          onClick={() => handleDownload("excel")}
          className="flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-purple-600 to-pink-500 px-4 py-3 text-sm font-semibold transition hover:opacity-90"
        >
          <Download size={18} />
          Download Excel
        </button>

        {/* JSON Download */}
        <button
          onClick={() => handleDownload("json")}
          className="flex items-center justify-center gap-2 rounded-xl border border-purple-400/30 bg-purple-500/10 px-4 py-3 text-sm font-semibold text-purple-200 transition hover:bg-purple-500/20"
        >
          <FileText size={18} />
          Download JSON
        </button>

        {/* Markdown Download */}
        <button
          onClick={() => handleDownload("markdown")}
          className="flex items-center justify-center gap-2 rounded-xl border border-pink-400/30 bg-pink-500/10 px-4 py-3 text-sm font-semibold text-pink-200 transition hover:bg-pink-500/20"
        >
          <FileText size={18} />
          Download Markdown
        </button>
      </div>
    </div>
  </motion.div>
)}

      {/* Security Note */}
      <div className="flex items-start gap-3 rounded-2xl border border-emerald-500/10 bg-emerald-500/[0.04] p-5">
        <ShieldCheck size={21} className="mt-0.5 shrink-0 text-emerald-400" />

        <div>
          <h3 className="text-sm font-semibold text-emerald-300">
            Document handling
          </h3>

          <p className="mt-1 text-xs leading-5 text-gray-500">
            Your PDF is processed through the DocuMind AI backend. Extracted
            tables, reconstruction results and validation information are
            returned to the workspace.
          </p>
        </div>
      </div>
         </motion.div>
    </>
  );
}