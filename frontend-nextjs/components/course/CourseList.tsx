"use client";

import { useEffect, useState, useMemo } from "react";
import { useRouter } from "next/navigation";

import {
    AlertDialog,
    AlertDialogAction,
    AlertDialogCancel,
    AlertDialogContent,
    AlertDialogDescription,
    AlertDialogFooter,
    AlertDialogHeader,
    AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import {
    Dialog,
    DialogContent,
    DialogHeader,
    DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

import CourseCard from "@/components/course/CourseCard";
import { useCourseStore } from "@/store/courseStore";
import CourseListSkeleton from "@/components/course/CourseListSkeleton";
import CreateCourseForm from "@/components/course/CreateCourseForm";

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

    const [selectedCourse, setSelectedCourseForEdit] = useState<Course | null>(
        null
    );
    const [courseToDelete, setCourseToDelete] = useState<string | null>(null);
    const [showAddDialog, setShowAddDialog] = useState(false);
    const [searchTerm, setSearchTerm] = useState("");

    useEffect(() => {
        fetchCourses();
    }, [fetchCourses]);

    const filteredCourses = useMemo(() => {
        if (!searchTerm) return courses;
        const term = searchTerm.toLowerCase();
        return courses.filter(
            (course) =>
                course.name.toLowerCase().includes(term) ||
                course.educational_level.toLowerCase().includes(term) ||
                (course.description?.toLowerCase().includes(term) ?? false)
        );
    }, [courses, searchTerm]);

    if (loading) return <CourseListSkeleton />;

    const handleSelectedCourse = (id: string) => {
        setSelectedCourse(id);
        router.push(`/courses/${id}`);
    };

    const handleEditCourse = (course: Course) => {
        setSelectedCourseForEdit(course);
    };

    const handleDeleteCourse = (id: string) => {
        setCourseToDelete(id);
    };

    const confirmDeleteCourse = () => {
        if (courseToDelete) {
            deleteCourse(courseToDelete);
            setCourseToDelete(null);
        }
    };

    return (
        <>
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 mb-4">
                <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                    Courses
                </h2>

                <div className="flex gap-2 w-full sm:w-auto">
                    <Input
                        type="text"
                        placeholder="Search courses..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                        className="w-full sm:w-64"
                    />
                    <Button onClick={() => setShowAddDialog(true)}>
                        + Add Course
                    </Button>
                </div>
            </div>

            <div className="flex gap-4 flex-wrap">
                {filteredCourses.length > 0 ? (
                    filteredCourses.map((course) => (
                        <CourseCard
                            key={course.id}
                            id={course.id}
                            name={course.name}
                            educational_level={course.educational_level}
                            description={
                                course.description || "No description available"
                            }
                            onClick={() => handleSelectedCourse(course.id)}
                            onEdit={() => handleEditCourse(course)}
                            onDelete={() => handleDeleteCourse(course.id)}
                        />
                    ))
                ) : (
                    <p className="text-gray-500 dark:text-gray-400 mt-4">
                        No courses found.
                    </p>
                )}
            </div>

            <Dialog open={showAddDialog} onOpenChange={setShowAddDialog}>
                <DialogContent className="sm:max-w-lg">
                    <DialogHeader className="border-b border-gray-200 pb-3">
                        <DialogTitle className="text-lg font-semibold text-gray-800">
                            Create a New Course
                        </DialogTitle>
                    </DialogHeader>

                    <CreateCourseForm
                        onSuccess={() => {
                            setShowAddDialog(false);
                            fetchCourses();
                        }}
                        onCancel={() => setShowAddDialog(false)}
                    />
                </DialogContent>
            </Dialog>

            <Dialog
                open={!!selectedCourse}
                onOpenChange={() => setSelectedCourseForEdit(null)}
            >
                <DialogContent className="sm:max-w-lg">
                    <DialogHeader className="border-b border-gray-200 pb-3">
                        <DialogTitle className="text-lg font-semibold text-gray-800">
                            Edit Course
                        </DialogTitle>
                    </DialogHeader>

                    {selectedCourse && (
                        <CreateCourseForm
                            initialData={selectedCourse}
                            onSuccess={() => {
                                setSelectedCourseForEdit(null);
                                fetchCourses();
                            }}
                            onCancel={() => setSelectedCourseForEdit(null)}
                            onSubmit={(data: CourseFormData) =>
                                updateCourse(selectedCourse.id, data)
                            }
                        />
                    )}
                </DialogContent>
            </Dialog>

            <AlertDialog
                open={!!courseToDelete}
                onOpenChange={() => setCourseToDelete(null)}
            >
                <AlertDialogContent>
                    <AlertDialogHeader>
                        <AlertDialogTitle>Delete this course?</AlertDialogTitle>
                        <AlertDialogDescription>
                            This action cannot be undone. Are you sure you want
                            to permanently delete this course?
                        </AlertDialogDescription>
                    </AlertDialogHeader>
                    <AlertDialogFooter>
                        <AlertDialogCancel
                            onClick={() => setCourseToDelete(null)}
                        >
                            Cancel
                        </AlertDialogCancel>
                        <AlertDialogAction onClick={confirmDeleteCourse}>
                            Yes, delete
                        </AlertDialogAction>
                    </AlertDialogFooter>
                </AlertDialogContent>
            </AlertDialog>
        </>
    );
};

export default CourseList;
