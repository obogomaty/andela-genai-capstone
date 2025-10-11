"use client";

import { useEffect, useState } from "react";
import { AppSidebar } from "@/components/layout/AppSidebar";
import Header from "@/components/layout/Header";
import { SidebarInset, SidebarProvider } from "@/components/ui/sidebar";
import {
    Dialog,
    DialogContent,
    DialogHeader,
    DialogTitle,
    DialogTrigger,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import CreateCourseForm from "@/components/course/CreateCourseForm";
import CourseTitleBadge from "@/components/course/CourseTitleBadge";
import CourseTitleSkeleton from "@/components/course/CourseTitleSkeleton";
import { useCourseStore } from "@/store/courseStore";
import { getRandomTailwindClass } from "@/utils/randomColorSelector";
import { COURSE_COLORS } from "@/lib/constants";

export default function Page() {
    const [activeCategory, setActiveCategory] = useState<string | null>(null);
    const [open, setOpen] = useState(false);
    const { courses, fetchCourses, loading, setSelectedCourse } =
        useCourseStore();

    const skeletonCount = 4;

    useEffect(() => {
        fetchCourses();
    }, [fetchCourses]);

    const handleClick = (course_id: string) => {
        setActiveCategory(course_id);
        setSelectedCourse(course_id);
    };

    return (
        <SidebarProvider>
            <AppSidebar />
            <SidebarInset>
                <Header />

                <div className="container mx-auto flex flex-1 flex-col gap-6 p-4 pt-10">
                    {/* Header Row */}
                    <div className="flex justify-between items-center">
                        <h2 className="text-xl font-semibold">Courses</h2>

                        {/* Add Course Dialog */}
                        <Dialog open={open} onOpenChange={setOpen}>
                            <DialogTrigger asChild>
                                <Button>+ Add Course</Button>
                            </DialogTrigger>
                            <DialogContent className="sm:max-w-lg">
                                <DialogHeader className="border-b border-gray-200 pb-3">
                                    <DialogTitle className="text-lg font-semibold text-gray-800">
                                        Create a New Course
                                    </DialogTitle>
                                </DialogHeader>

                                <div className="mt-4">
                                    <CreateCourseForm
                                        onSuccess={() => {
                                            setOpen(false);
                                            fetchCourses();
                                        }}
                                        onCancel={() => setOpen(false)}
                                    />
                                </div>
                            </DialogContent>
                        </Dialog>
                    </div>

                    {/* Courses Section */}
                    <div className="grid auto-rows-min gap-4 md:grid-cols-4">
                        {loading ? (
                            Array.from({ length: skeletonCount }).map(
                                (_, i) => <CourseTitleSkeleton key={i} />
                            )
                        ) : courses && courses.length > 0 ? (
                            courses
                                .slice(0, 4)
                                .map((course) => (
                                    <CourseTitleBadge
                                        key={course.id}
                                        label={course.name}
                                        colorClass={getRandomTailwindClass(
                                            COURSE_COLORS
                                        )}
                                        active={activeCategory === course.id}
                                        onClick={() => handleClick(course.id)}
                                    />
                                ))
                        ) : (
                            <p className="text-gray-500">No courses found.</p>
                        )}
                    </div>

                    {/* Placeholder for extended content */}
                    <div className="bg-muted/50 min-h-[100vh] flex-1 rounded-xl md:min-h-min" />
                </div>
            </SidebarInset>
        </SidebarProvider>
    );
}
