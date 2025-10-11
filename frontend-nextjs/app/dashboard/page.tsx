"use client";

import { AppSidebar } from "@/components/layout/AppSidebar";
import CourseTitleBadge from "@/components/course/CourseTitleBadge";
import CourseTitleSkeleton from "@/components/course/CourseTitleSkeleton";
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
import { useEffect, useState } from "react";
import CreateCourseForm from "@/components/course/CreateCourseForm";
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
                    {/*  TODO: Greeting Message Component here*/}
                    <div className="flex justify-between items-center">
                        <h2 className="text-xl font-semibold">Courses</h2>

                        <Dialog open={open} onOpenChange={setOpen}>
                            <DialogTrigger asChild>
                                <Button className="bg-blue-600 hover:bg-blue-700 text-white">
                                    Add Course
                                </Button>
                            </DialogTrigger>
                            <DialogContent className="sm:max-w-lg">
                                <DialogHeader>
                                    <DialogTitle>
                                        Create a New Course
                                    </DialogTitle>
                                </DialogHeader>

                                <CreateCourseForm
                                    onSuccess={() => setOpen(false)}
                                />
                            </DialogContent>
                        </Dialog>
                    </div>

                    {/* Recent Courses Interacted with  */}
                    <div className="grid auto-rows-min gap-4 md:grid-cols-4">
                        {loading
                            ? Array.from({ length: skeletonCount }).map(
                                  (_, i) => <CourseTitleSkeleton key={i} />
                              )
                            : courses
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
                                  ))}

                        {!courses && <>No Course</>}
                    </div>

                    <div className="bg-muted/50 min-h-[100vh] flex-1 rounded-xl md:min-h-min" />
                </div>
            </SidebarInset>
        </SidebarProvider>
    );
}
