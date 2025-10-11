"use client";

import { useEffect } from "react";
import { useParams } from "next/navigation";
import { useCourseStore } from "@/store/courseStore";

export default function CourseDetailsPage() {
    const { id } = useParams();
    const { selectedCourse, setSelectedCourse, loading, error } =
        useCourseStore();

    useEffect(() => {
        if (id) {
            setSelectedCourse(id as string);
        }
    }, [id, setSelectedCourse]);

    if (loading) {
        return (
            <div className="flex justify-center items-center h-64 text-gray-500">
                Loading course details...
            </div>
        );
    }

    if (error) {
        return (
            <div className="text-red-500 text-center mt-8">
                Failed to load course details: {error}
            </div>
        );
    }

    if (!selectedCourse) {
        return (
            <div className="text-gray-500 text-center mt-8">
                No course details available.
            </div>
        );
    }

    return (
        <div className="max-w-2xl mx-auto mt-8 p-6 border rounded-lg bg-white shadow">
            <h1 className="text-2xl font-bold mb-4">{selectedCourse.name}</h1>
            <p className="text-gray-700 mb-4">{selectedCourse.description}</p>
            <p className="text-sm text-gray-500">
                Educational Level:{" "}
                <span className="font-medium">
                    {selectedCourse.educational_level}
                </span>
            </p>
        </div>
    );
}
