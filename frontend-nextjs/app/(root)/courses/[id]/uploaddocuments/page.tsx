"use client";

import React, { useState, useCallback, useRef, DragEvent } from "react";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { Upload, Trash2, Loader2 } from "lucide-react";
import { toast } from "sonner";
import { useParams } from "next/navigation";
import { courseService } from "@/services/course";
import { getAppConfigFromLocalStorage } from "@/utils/localStorage";

const FileUpload = () => {
    const { id } = useParams<{ id: string }>();
    const [files, setFiles] = useState<File[]>([]);
    const [uploading, setUploading] = useState(false);
    const [progress, setProgress] = useState<number>(0);
    const fileInputRef = useRef<HTMLInputElement | null>(null);

    const handleFiles = (newFiles: FileList | null) => {
        if (!newFiles) return;

        const config = getAppConfigFromLocalStorage();
        const uploadRules = config?.upload;

        if (!uploadRules) {
            toast.error("Upload configuration not found.");
            return;
        }

        console.log({ config, uploadRules });

        const allowedExtensions = uploadRules.allowed_files || [];
        const maxSize = uploadRules.max_size_bytes || 5 * 1024 * 1024;

        const validFiles: File[] = [];
        const rejectedFiles: string[] = [];

        Array.from(newFiles).forEach((file) => {
            const extension = "." + file.name.split(".").pop()?.toLowerCase();

            if (!allowedExtensions.includes(extension)) {
                rejectedFiles.push(`${file.name} (Invalid type: ${extension})`);
            } else if (file.size > maxSize) {
                const sizeMB = (maxSize / (1024 * 1024)).toFixed(1);
                rejectedFiles.push(`${file.name} (Too large > ${sizeMB} MB)`);
            } else if (
                !files.some((f) => f.name === file.name && f.size === file.size)
            ) {
                validFiles.push(file);
            }
        });

        if (rejectedFiles.length > 0) {
            toast.error(
                `Some files were rejected:\n${rejectedFiles.join("\n")}`,
                { duration: 6000 }
            );
        }

        if (validFiles.length > 0) {
            setFiles((prev) => [...prev, ...validFiles]);
        }
    };

    const handleDrop = useCallback(
        (e: DragEvent<HTMLDivElement>) => {
            e.preventDefault();
            e.stopPropagation();
            const droppedFiles = e.dataTransfer.files;
            handleFiles(droppedFiles);
        },
        [files]
    );

    const handleDragOver = (e: DragEvent<HTMLDivElement>) => {
        e.preventDefault();
        e.stopPropagation();
    };

    const handleBrowse = () => {
        fileInputRef.current?.click();
    };

    const handleDelete = (index: number) => {
        setFiles((prev) => prev.filter((_, i) => i !== index));
    };

    const handleUpload = async () => {
        if (files.length === 0 || !id) return;

        setUploading(true);
        setProgress(0);

        const formData = new FormData();
        files.forEach((file) => formData.append("files", file));

        try {
            await courseService.uploadCourseDocuments(id, files);
            // await courseService.uploadCourseDocuments(selectedCourse!.id, files);

            for (let i = 0; i <= 100; i += 10) {
                await new Promise((r) => setTimeout(r, 80));
                setProgress(i);
            }

            toast.success("Files uploaded successfully!");
            setFiles([]);
        } catch (error: any) {
            toast.error(error.message || "Upload failed");
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="w-full max-w-md mx-auto">
            <div
                onDrop={handleDrop}
                onDragOver={handleDragOver}
                onClick={handleBrowse}
                className="border-2 border-dashed border-gray-300 dark:border-gray-700 rounded-2xl p-6 text-center cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-800 transition"
            >
                <Upload className="mx-auto h-8 w-8 text-gray-400" />
                <p className="mt-2 text-sm text-gray-600 dark:text-gray-300">
                    Drag & drop files here, or click to browse
                </p>
            </div>

            <input
                type="file"
                multiple
                ref={fileInputRef}
                onChange={(e) => handleFiles(e.target.files)}
                className="hidden"
            />

            {files.length > 0 && (
                <div className="mt-4 space-y-2">
                    <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300">
                        Selected Files ({files.length})
                    </h3>
                    <ul className="space-y-1 text-sm text-gray-600 dark:text-gray-400">
                        {files.map((file, i) => (
                            <li
                                key={i}
                                className="flex justify-between items-center bg-gray-50 dark:bg-gray-800 px-3 py-2 rounded-md group"
                            >
                                <div className="flex flex-col text-left truncate">
                                    <span className="truncate max-w-[200px]">
                                        {file.name}
                                    </span>
                                    <span className="text-xs text-gray-400">
                                        {(file.size / 1024).toFixed(1)} KB
                                    </span>
                                </div>
                                <button
                                    onClick={(e) => {
                                        e.stopPropagation();
                                        handleDelete(i);
                                    }}
                                    className="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-500 transition"
                                    aria-label="Delete file"
                                >
                                    <Trash2 className="h-4 w-4" />
                                </button>
                            </li>
                        ))}
                    </ul>
                </div>
            )}

            {uploading && (
                <div className="mt-3">
                    <Progress value={progress} className="h-2" />
                    <p className="text-xs text-gray-500 mt-1">
                        Uploading... {progress}%
                    </p>
                </div>
            )}

            <div className="flex justify-between items-center mt-5">
                <Button
                    variant="outline"
                    onClick={handleBrowse}
                    disabled={uploading}
                    className="rounded-lg"
                >
                    Add More Files
                </Button>

                <Button
                    onClick={handleUpload}
                    disabled={files.length === 0 || uploading}
                    className="rounded-lg flex items-center gap-2"
                >
                    {uploading ? (
                        <>
                            <Loader2 className="h-4 w-4 animate-spin" />
                            Uploading...
                        </>
                    ) : (
                        <>
                            <Upload className="h-4 w-4" />
                            Upload {files.length > 0 ? `(${files.length})` : ""}
                        </>
                    )}
                </Button>
            </div>
        </div>
    );
};

export default FileUpload;
