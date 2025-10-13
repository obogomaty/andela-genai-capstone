import { toast } from "sonner";
import { fetchAPI, FetchAPIOptions, APIError } from "@/utils/fetch-api";
import { normalizeURL } from "@/utils/url";

export async function safeFetch<T>(
    url: string,
    options: FetchAPIOptions
): Promise<T> {
    url = normalizeURL(url);
    try {
        return await fetchAPI<T>(url, options);
    } catch (error: unknown) {
        if (error instanceof APIError) {
            toast.error(
                error.message || `Request failed with status ${error.status}`
            );
        } else if (error instanceof Error) {
            toast.error(error.message);
        } else {
            toast.error("Something went wrong");
        }

        throw error;
    }
}
