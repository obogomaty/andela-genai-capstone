"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

import CourseCard from "@/components/course/CourseCard";
import { useCourseStore } from "@/store/courseStore";
import CourseListSkeleton from "@/components/course/CourseListSkeleton";

const CourseList = () => {
    const router = useRouter();
    const {
        courses,
        fetchCourses,
        loading,
        setSelectedCourse,
        deleteCourse,
        updateCourse,
    } = useCourseStore();

    useEffect(() => {
        fetchCourses();
    }, [fetchCourses]);

    if (loading) {
        return <CourseListSkeleton />;
    }

    const handleEditCourse = (id: string, course: Course) => {
        /* TODO: use dialog load the corresponding course and then handle the update from there */
        updateCourse(id, course);
    };
    const handleDeleteCourse = (id: string) => {
        /* TODO: Alert the user before deleting course. Show an alert */
        deleteCourse(id);
    };

    const handleSelectedCourse = (id: string) => {
        setSelectedCourse(id);
        router.push(`/courses/${id}`);
    };

    return (
        <div className="flex gap-4 flex-wrap">
            {courses.map((course) => (
                <CourseCard
                    key={course.id}
                    id={course.id}
                    name={course.name}
                    educational_level={course.educational_level}
                    description={course.description}
                    onClick={() => handleSelectedCourse(course.id)}
                    onEdit={() => handleEditCourse(course.id, course)}
                    onDelete={() => handleDeleteCourse(course.id)}
                />
            ))}
        </div>
    );
};

export default CourseList;
