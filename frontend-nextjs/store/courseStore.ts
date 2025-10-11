import { create } from "zustand";
import { devtools, persist } from "zustand/middleware";
import { toast } from "sonner";
import { courseService } from "@/services/course";

type CourseState = {
    courses: Course[];
    selectedCourse: Course | null;
    loading: boolean;
    error: string | null;
    fetchCourses: (params?: { skip?: number; limit?: number }) => Promise<void>;
    setSelectedCourse: (courseId: string) => void;
    fetchCourseById: (id: string) => Promise<void>;
    createCourse: (data: Omit<Course, "id">) => Promise<void>;
    updateCourse: (
        id: string,
        data: Partial<Omit<Course, "id" | "user_id">>
    ) => Promise<void>;
    deleteCourse: (id: string) => Promise<void>;
};

export const useCourseStore = create<CourseState>()(
    devtools(
        persist(
            (set, get) => ({
                courses: [],
                selectedCourse: null,
                loading: false,
                error: null,

                fetchCourses: async (params) => {
                    set({ loading: true, error: null });
                    try {
                        const courses = await courseService.getCourses(params);
                        set({ courses });
                    } catch (error: any) {
                        set({
                            error: error.message || "Failed to load courses",
                        });
                    } finally {
                        set({ loading: false });
                    }
                },

                setSelectedCourse: async (courseId: string) => {
                    const { courses } = get();
                    let found = courses.find((c) => c.id === courseId) || null;

                    if (!found) {
                        found = await courseService.getCourseById(courseId);
                    }

                    set({ selectedCourse: found });
                },

                fetchCourseById: async (id) => {
                    set({ loading: true, error: null });
                    try {
                        const course = await courseService.getCourseById(id);
                        set({ selectedCourse: course });
                    } catch (error: any) {
                        set({
                            error: error.message || "Failed to fetch course",
                        });
                    } finally {
                        set({ loading: false });
                    }
                },

                createCourse: async (data) => {
                    set({ loading: true, error: null });
                    try {
                        const newCourse =
                            await courseService.createCourse(data);
                        set({ courses: [...get().courses, newCourse] });
                        toast.success("Course created successfully!");
                    } catch (error: any) {
                        toast.error(error.message || "Failed to create course");
                        set({
                            error: error.message || "Failed to create course",
                        });
                    } finally {
                        set({ loading: false });
                    }
                },

                updateCourse: async (id, data) => {
                    set({ loading: true, error: null });
                    try {
                        const updatedCourse = await courseService.updateCourse(
                            id,
                            data
                        );
                        set({
                            courses: get().courses.map((c) =>
                                c.id === id ? updatedCourse : c
                            ),
                        });
                        toast.success("Course updated successfully!");
                    } catch (error: any) {
                        toast.error(error.message || "Failed to update course");
                        set({
                            error: error.message || "Failed to update course",
                        });
                    } finally {
                        set({ loading: false });
                    }
                },

                deleteCourse: async (id) => {
                    set({ loading: true, error: null });
                    try {
                        await courseService.deleteCourse(id);
                        set({
                            courses: get().courses.filter((c) => c.id !== id),
                        });
                        toast.success("Course deleted successfully!");
                    } catch (error: any) {
                        toast.error(error.message || "Failed to delete course");
                        set({
                            error: error.message || "Failed to delete course",
                        });
                    } finally {
                        set({ loading: false });
                    }
                },
            }),
            {
                name: "course-storage",
            }
        ),
        { name: "courseStore" }
    )
);
