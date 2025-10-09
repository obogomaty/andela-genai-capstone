"use client";

import { toast } from "sonner";
import { useCallback } from "react";

import { APIError } from "@/utils/fetch-api";
import { logDevError } from "@/utils/logDevError";

export function useAPIErrorHandler() {
    const handleAPIError = useCallback((error: unknown) => {
        logDevError("API Error caught", error);

        if (error instanceof APIError) {
            switch (error.status) {
                case 400:
                    toast.error(
                        error.message ||
                            "Invalid request. Please check your input."
                    );
                    break;
                case 401:
                    toast.error("You are not authorized. Please log in again.");
                    break;
                case 403:
                    toast.error(
                        "You don’t have permission to perform this action."
                    );
                    break;
                case 404:
                    toast.error("The requested resource was not found.");
                    break;
                case 409:
                    toast.error(
                        error.message || "Conflict: The record already exists."
                    );
                    break;
                case 500:
                    toast.error(
                        "A server error occurred. Please try again later."
                    );
                    break;
                default:
                    toast.error(
                        error.message || "An unexpected error occurred."
                    );
            }
        } else if (error instanceof Error) {
            toast.error(error.message || "An unknown error occurred.");
        } else {
            toast.error("An unexpected issue occurred.");
        }
    }, []);

    return { handleAPIError };
}
