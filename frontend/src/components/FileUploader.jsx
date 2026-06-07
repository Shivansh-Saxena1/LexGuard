import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Upload,
  FileText,
  File,
  X,
  AlertCircle,
  CheckCircle2,
} from 'lucide-react';
import { ACCEPTED_FILE_TYPES, MAX_FILE_SIZE, formatFileSize } from '../utils/constants';

export default function FileUploader({
  onFilesSelected,
  maxFiles = 5,
  disabled = false,
}) {
  const onDrop = useCallback(
    (acceptedFiles, rejectedFiles) => {
      if (rejectedFiles.length > 0) {
        const errors = rejectedFiles.map((f) => {
          if (f.errors[0]?.code === 'file-too-large') {
            return `${f.file.name} is too large (max 50MB)`;
          }
          if (f.errors[0]?.code === 'file-invalid-type') {
            return `${f.file.name} is not a supported file type (PDF, DOCX, TXT only)`;
          }
          return `${f.file.name}: ${f.errors[0]?.message || 'Invalid file'}`;
        });
        alert(errors.join('\n'));
      }

      if (acceptedFiles.length > 0) {
        onFilesSelected(acceptedFiles.slice(0, maxFiles));
      }
    },
    [onFilesSelected, maxFiles]
  );

  const { getRootProps, getInputProps, isDragActive, isDragAccept, isDragReject } =
    useDropzone({
      onDrop,
      accept: ACCEPTED_FILE_TYPES,
      maxSize: MAX_FILE_SIZE,
      maxFiles,
      disabled,
      multiple: true,
    });

  const getBorderColor = () => {
    if (isDragReject) return 'border-risk-critical bg-risk-critical/5';
    if (isDragAccept) return 'border-risk-low bg-risk-low/5';
    if (isDragActive) return 'border-brand-gold bg-brand-gold/5';
    return 'border-gray-300 bg-gray-50 hover:border-brand-gold/50 hover:bg-brand-gold/5 dark:border-gray-600 dark:bg-gray-800/50 dark:hover:border-brand-gold/30 dark:hover:bg-brand-gold/5';
  };

  return (
    <div
      {...getRootProps()}
      className={`relative cursor-pointer rounded-xl border-2 border-dashed p-8 text-center transition-all duration-200 ${getBorderColor()} ${
        disabled ? 'cursor-not-allowed opacity-50' : ''
      }`}
      role="button"
      tabIndex={0}
      aria-label="Drag and drop files here or click to browse. Accepts PDF, DOCX, and TXT files up to 50MB."
    >
      <input {...getInputProps()} />

      <AnimatePresence mode="wait">
        {isDragActive ? (
          <motion.div
            key="dragging"
            initial={{ scale: 0.95, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0.95, opacity: 0 }}
            className="flex flex-col items-center"
          >
            {isDragReject ? (
              <>
                <AlertCircle className="mb-3 h-12 w-12 text-risk-critical" />
                <p className="text-lg font-semibold text-risk-critical">
                  Unsupported file type
                </p>
                <p className="mt-1 text-sm text-gray-500">
                  Please upload PDF, DOCX, or TXT files only
                </p>
              </>
            ) : (
              <>
                <CheckCircle2 className="mb-3 h-12 w-12 text-risk-low" />
                <p className="text-lg font-semibold text-risk-low">
                  Drop your files here!
                </p>
                <p className="mt-1 text-sm text-gray-500">
                  Release to upload
                </p>
              </>
            )}
          </motion.div>
        ) : (
          <motion.div
            key="idle"
            initial={{ scale: 0.95, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0.95, opacity: 0 }}
            className="flex flex-col items-center"
          >
            <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-brand-navy/10 dark:bg-brand-gold/10">
              <Upload className="h-8 w-8 text-brand-navy dark:text-brand-gold" />
            </div>
            <p className="text-lg font-semibold text-brand-navy dark:text-white">
              Drag & drop your contract here
            </p>
            <p className="mt-2 text-sm text-gray-500 dark:text-gray-400">
              or <span className="font-medium text-brand-gold underline">click to browse</span> your files
            </p>
            <div className="mt-4 flex flex-wrap items-center justify-center gap-2">
              {['PDF', 'DOCX', 'TXT'].map((type) => (
                <span
                  key={type}
                  className="rounded-md bg-brand-navy/10 px-2.5 py-1 text-xs font-medium text-brand-navy dark:bg-brand-gold/10 dark:text-brand-gold"
                >
                  <FileText className="mr-1 inline h-3 w-3" />
                  {type}
                </span>
              ))}
              <span className="text-xs text-gray-400">Max 50MB each</span>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
