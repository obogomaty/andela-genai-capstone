"use client";

import CourseCardSkeleton from "@/components/course/CourseCardSkeleton";

const CourseListSkeleton = () => {
    const skeletonCount = 6;

    return (
        <div className="flex gap-4 flex-wrap">
            {Array.from({ length: skeletonCount }).map((_, index) => (
                <CourseCardSkeleton key={index} />
            ))}
        </div>
    );
};

export default CourseListSkeleton;
