import { LOCAL_STORAGE_TOKEN } from "@/lib/constants";
import {
    getTokenFromLocalStorage,
    clearLocalStorage,
} from "@/utils/localStorage";
import { createAPIClient } from "@/utils/fetch-api";
import { getAPIURL } from "@/utils/get-api-url";

export function ensureAuthenticated() {
    const token = getTokenFromLocalStorage();
    if (!token) {
        redirectToLogin();
    }
    return token;
}

export function redirectToLogin() {
    clearLocalStorage(LOCAL_STORAGE_TOKEN);
    window.location.href = "/auth/login";
}

export function createAuthorizedClient() {
    const token = ensureAuthenticated();
    return createAPIClient(getAPIURL(), token);
}
