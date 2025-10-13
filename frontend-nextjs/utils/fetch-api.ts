import { redirectToLogin } from "@/utils/auth";
import { safeFetch } from "./safeFetch";
import { toast } from "sonner";

import { normalizeURL } from "@/utils/url";

type NextFetchRequestConfig = {
    revalidate?: number | false;
    tags?: string[];
};

export interface FetchAPIOptions {
    method: "GET" | "POST" | "PUT" | "DELETE";
    token?: string;
    body?: Record<string, unknown>;
    next?: NextFetchRequestConfig;
}

export class APIError extends Error {
    status: number;
    data: any;

    constructor(status: number, message: string, data?: any) {
        super(message);
        this.status = status;
        this.data = data;
    }
}

export async function fetchAPI<T>(
    url: string,
    options: FetchAPIOptions
): Promise<T> {
    const { method, token, body, next } = options;
    url = normalizeURL(url);

    const requestConfig: RequestInit & { next?: NextFetchRequestConfig } = {
        method,
        headers: {
            "Content-Type": "application/json",
            ...(token && { Authorization: `Bearer ${token}` }),
        },
        ...(body && { body: JSON.stringify(body) }),
        ...(next && { next }),
    };

    try {
        const response = await fetch(url, requestConfig);
        const contentType = response.headers.get("content-type");
        const data = contentType?.includes("application/json")
            ? await response.json()
            : await response.text();

        if (!response.ok) {
            const message =
                (data as any)?.message ||
                response.statusText ||
                "Unknown error";
            if (response.status === 401 || response.status === 403) {
                redirectToLogin();
            }
            toast.error(message);
            throw new Error(message);
        }

        return data as T;
    } catch (error) {
        // logDevError(`[fetchAPI] ${method} ${url} failed`, error);
        if (error instanceof APIError) throw error;
        throw error;
    }
}

export function createAPIClient(baseURL: string, token?: string) {
    return {
        get: <T>(endpoint: string, next?: FetchAPIOptions["next"]) =>
            safeFetch<T>(`${baseURL}${endpoint}`, {
                method: "GET",
                token,
                next,
            }),

        post: <T>(endpoint: string, body?: Record<string, unknown>) =>
            safeFetch<T>(`${baseURL}${endpoint}`, {
                method: "POST",
                body,
                token,
            }),

        put: <T>(endpoint: string, body?: Record<string, unknown>) =>
            safeFetch<T>(`${baseURL}${endpoint}`, {
                method: "PUT",
                body,
                token,
            }),

        delete: <T>(endpoint: string) =>
            safeFetch<T>(`${baseURL}${endpoint}`, { method: "DELETE", token }),

        postFormData: async <T>(endpoint: string, formData: FormData) => {
            const res = await fetch(`${baseURL}${endpoint}`, {
                method: "POST",
                headers: {
                    Authorization: token ? `Bearer ${token}` : "",
                },
                body: formData,
            });

            if (!res.ok) {
                const error = await res.text();
                throw new Error(error || "Upload failed");
            }

            return (await res.json()) as T;
        },
    };
}
