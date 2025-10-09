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

const courses: Array<{ label: string; colorClass: string }> = [
    { label: "Biology", colorClass: "bg-blue-500" },
    { label: "Physics", colorClass: "bg-green-500" },
    { label: "Chemistry", colorClass: "bg-yellow-500" },
    { label: "Oncology", colorClass: "bg-pink-500" },
];

export default function Page() {
    const [loading, setLoading] = useState(true);
    const [activeCategory, setActiveCategory] = useState<string | null>(null);
    const [open, setOpen] = useState(false);

    useEffect(() => {
        const timer = setTimeout(() => setLoading(false), 8000);
        return () => clearTimeout(timer);
    }, []);

    const handleClick = (category: string) => {
        setActiveCategory(category);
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

                    {/* Recent Course  */}
                    {/* TODO: Get data from the BE. it is static at the moment */}
                    <div className="grid auto-rows-min gap-4 md:grid-cols-4">
                        {loading
                            ? Array.from({ length: courses.length }).map(
                                  (_, i) => <CourseTitleSkeleton key={i} />
                              )
                            : courses.map((course) => (
                                  <CourseTitleBadge
                                      key={course.label}
                                      label={course.label}
                                      colorClass={course.colorClass}
                                      active={activeCategory === course.label}
                                      onClick={() => handleClick(course.label)}
                                  />
                              ))}

                        {courses.length <= 0 && <>No Course</>}
                    </div>

                    <div className="bg-muted/50 min-h-[100vh] flex-1 rounded-xl md:min-h-min" />
                </div>
            </SidebarInset>
        </SidebarProvider>
    );
}
