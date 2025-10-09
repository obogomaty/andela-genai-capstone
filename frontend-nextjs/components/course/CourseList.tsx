"use client";

import { useEffect, useState } from "react";
import { courseService } from "@/services/course";
import CourseCard from "@/components/course/CourseCard";

// TODO: Global state management for courses (e.g., React Context or Zustand)
const CourseList = () => {
    const [courses, setCourses] = useState<Course[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchCourses = async () => {
            try {
                const response = await courseService.getCourses({
                    skip: 0,
                    limit: 10,
                });
                setCourses(response);
            } catch (error) {
                console.error("Failed to fetch courses:", error);
            } finally {
                setLoading(false);
            }
        };

        fetchCourses();
    }, []);

    if (loading) {
        return <p className="text-gray-500">Loading courses...</p>;
    }

    if (courses.length === 0) {
        return <p className="text-gray-500">No courses available.</p>;
    }

    return (
        <div className="flex gap-4 flex-wrap">
            {courses.map((course) => (
                <CourseCard
                    key={course.id}
                    id={course.id}
                    name={course.name}
                    educational_level={course.educational_level}
                    description={course.description}
                    user_id={course.user_id}
                />
            ))}
        </div>
    );
};

export default CourseList;
