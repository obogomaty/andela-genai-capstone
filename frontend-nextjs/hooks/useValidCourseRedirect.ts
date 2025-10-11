"use client";

import { useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { useCourseStore } from "@/store/courseStore";

export function useValidCourseRedirect(path: string) {
    const { id } = useParams();
    const router = useRouter();
    const { courses, fetchCourses, setSelectedCourse, loading } =
        useCourseStore();

    useEffect(() => {
        const handleRedirect = async () => {
            const isInvalidId =
                !id || id === "undefined" || typeof id !== "string";

            if (isInvalidId) {
                fetchCourses();
                const updatedCourses = useCourseStore.getState().courses;

                if (updatedCourses.length > 0) {
                    const firstCourse = updatedCourses[0];
                    setSelectedCourse(firstCourse.id);
                    router.replace(`/courses/${firstCourse.id}/${path}`);
                }
                return;
            }

            const found = courses.find((c) => c.id === id);
            if (found) {
                setSelectedCourse(id);
            } else {
                await fetchCourses();
                const updatedCourses = useCourseStore.getState().courses;

                if (updatedCourses.length > 0) {
                    const firstCourse = updatedCourses[0];
                    setSelectedCourse(firstCourse.id);
                    router.replace(`/courses/${firstCourse.id}/${path}`);
                }
            }
        };

        if (!loading) {
            handleRedirect();
        }
    }, []);
}
