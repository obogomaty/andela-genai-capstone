import { createAPIClient, fetchAPI, FetchAPIOptions } from "@/utils/fetch-api";
import { getAPIURL } from "@/utils/get-api-url";
import { setTokenToLocalStorage } from "@/utils/localStorage";

const BASE_URL = getAPIURL();

// TODO: Refactor to remove duplicate codes

export async function loginService(email: string) {
    const url = new URL("/v1/auth/login", BASE_URL);

    try {
        const response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                email,
            }),
        });

        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`Login failed: ${response.status} ${errorText}`);
        }

        return response.json();
    } catch (error) {
        console.error("Auth Login Service Error:", error);
    }
}

export async function verifyService(token: string) {
    const url = new URL("/v1/auth/verify", BASE_URL);

    const options: FetchAPIOptions = {
        method: "POST",
        body: { token },
    };

    return await fetchAPI<VerificationResponse>(url.href, options);
}

export const authService = {
    verify: async (token: string): Promise<VerificationResponse> => {
        const api = createAPIClient(BASE_URL);
        const response = await api.post<VerificationResponse>(
            "/v1/auth/verify",
            { token }
        );

        if (!response?.access_token) {
            throw new Error("Invalid or expired token");
        }

        setTokenToLocalStorage(response.access_token);

        return response;
    },
};
