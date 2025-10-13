export const normalizeURL = (urlString: string): string => {
   const url = new URL(urlString);

   url.pathname = url.pathname.replace(/\/+/g, '/');
   return url.href;
};
