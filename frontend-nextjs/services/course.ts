import { createAuthorizedClient } from "@/utils/auth";

export const courseService = {
    getCourses: (params?: { skip?: number; limit?: number }) => {
        const api = createAuthorizedClient();

        const query = new URLSearchParams();
        if (params?.skip !== undefined)
            query.append("skip", String(params.skip));
        if (params?.limit !== undefined)
            query.append("limit", String(params.limit));

        const queryString = query.toString() ? `?${query.toString()}` : "";
        return api.get<Course[]>(`/v1/courses${queryString}`);
    },

    getCourseById: (id: string) => {
        const api = createAuthorizedClient();
        return api.get<Course>(`/v1/courses/${id}`);
    },

    createCourse: (data: Omit<Course, "id">) => {
        const api = createAuthorizedClient();
        return api.post<Course>("/v1/courses", data);
    },

    updateCourse: (
        id: string,
        data: Partial<Omit<Course, "id" | "user_id">>
    ) => {
        const api = createAuthorizedClient();
        return api.put<Course>(`/v1/courses/${id}`, data);
    },

    deleteCourse: (id: string) => {
        const api = createAuthorizedClient();
        return api.delete<{ success: boolean }>(`/v1/courses/${id}`);
    },

    uploadCourseDocuments: async (id: string, files: File[]) => {
        const api = createAuthorizedClient();

        const formData = new FormData();
        files.forEach((file) => {
            formData.append("file", file);
        });

        return api.postFormData<{ success: boolean }>(
            `/v1/courses/${id}/upload`,
            formData
        );
    },
};
