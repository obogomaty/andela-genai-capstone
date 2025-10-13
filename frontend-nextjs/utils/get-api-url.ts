export function getAPIURL() {
   const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';
   console.log(`API Base URL: ${apiUrl}`);

   return apiUrl;
}
