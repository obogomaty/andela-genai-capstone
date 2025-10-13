import { fetchAPI, FetchAPIOptions } from "@/utils/fetch-api";
import { getAPIURL } from "@/utils/get-api-url";

const BASE_URL = getAPIURL();

export async function getConfig() {
    const url = `${BASE_URL}/config`;

    const options: FetchAPIOptions = {
        method: "GET",
    };

    return await fetchAPI(url.href, options);
}
